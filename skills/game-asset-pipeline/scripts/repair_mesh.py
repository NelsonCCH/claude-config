"""Form repair for image-to-3D meshes (Tripo and the like), without a new generation (see the skill's SKILL.md, Blender step).

Two repairs, generic first, then shape-aware:
  smooth   feature-preserving Taubin smoothing of the welded surface; vertices on sharp creases (rims, box edges) and
           open boundaries are pinned. Topology and UVs are untouched, so Tripo's own texture rides along unbaked.
           Works on any mesh. Removes small dents; large crumples survive unless it also rounds the rims.
  lathe    for meshes detected as rotationally symmetric about the vertical axis (cups, cans, jars, bottles, tubs):
           the radial profile is read off the mesh (per profile direction, the median over all azimuths, so a dent on
           one side does not move it), simplified, and revolved into a clean surface with analytic UVs (side band with
           the seam at the back, top and bottom caps as discs). The old texture is then transferred by a Cycles
           selected-to-active bake (Blender, headless) from the raw mesh onto those UVs.

    python <skill>/scripts/repair_mesh.py analyse <raw.glb>                    symmetry + lumpiness report (JSON)
    python <skill>/scripts/repair_mesh.py smooth <raw.glb> <out.glb> [--iters 40] [--size 0.12]
    python <skill>/scripts/repair_mesh.py lathe <raw.glb> <out_dir> [--size 0.12] [--tex 2048]
        -> out_dir/raw.glb (raw mesh in the game frame, metallic 0), lathe_untextured.glb, lathe_bake.png,
           lathe.glb (the repaired master), lathe.json (profile, metrics, bake settings)
    blender -b --factory-startup --python <skill>/scripts/repair_mesh.py -- bake <hi.glb> <lo.glb> <out.png> \
        <size_px> <cage_extrusion_m> <max_ray_m>                                   (called by `lathe`)

Frames: internally the Blender frame of a2i11_mesh.load_raw (Z up, bbox centre 0, longest side 1). Exports are the
game frame Tripo uses (glTF Y up, front +X, base centre at the origin, longest side = --size metres), so a repaired
mesh drops in where the raw one was. Every export of one source uses the raw mesh's transform, so sizes compare.
Measures (all in % of the object's largest radius, area-weighted surface samples):
  radial_dev_rms / _p95   distance of the surface from its own surface of revolution (lumpiness); symmetric only
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
SYM_MAX_DEV = 0.05      # symmetric if the rms radial deviation is under 5% of the largest radius ...
SYM_MIN_COVER = 0.97    # ... and samples cover >= 97% of the azimuth bins on the side (no open sector)
CAP_NZ = 0.7            # profile segments whose normal is more vertical than this at either end are the caps


# ---------------------------------------------------------------- shared (system Python)

def load(path: Path):
    """-> dict: v (n,3) Blender frame normalised, f, uv, tex (RGB uint8), xf (centre, scale) to undo normalisation."""
    import numpy as np
    import trimesh
    s = trimesh.load(str(path), force="scene")
    geoms = list(s.geometry.values())
    assert len(geoms) == 1, f"{path}: {len(geoms)} geometries"
    g = geoms[0]
    v = np.asarray(g.vertices, np.float64)
    v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
    lo, hi = v.min(0), v.max(0)
    c, s_ = (lo + hi) / 2, float((hi - lo).max())
    tex = np.asarray(g.visual.material.baseColorTexture.convert("RGB"))
    return {"v": (v - c) / s_, "f": np.asarray(g.faces, np.int64), "uv": np.asarray(g.visual.uv, np.float64),
            "tex": tex}


def weld(v, f):
    import numpy as np
    q = np.round(v * 2 ** 20).astype(np.int64)
    _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    return v[first], inv[f], inv


def game_xf(v_ref, size_m: float):
    """The export transform fixed by a reference mesh (the raw one): base centre at 0, longest side = size_m."""
    import numpy as np
    lo, hi = v_ref.min(0), v_ref.max(0)
    return np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]), size_m / float((hi - lo).max())


def export(v, f, uv, tex, out: Path, xf, normals_deg: float = 40.0):
    """GLB in the game frame (glTF Y up, front +X as Tripo), smooth normals under normals_deg, metallic 0."""
    import numpy as np
    import trimesh
    from PIL import Image
    from gen9_build import corner_normals
    vw, fw, _ = weld(v, f)
    cn = corner_normals(vw, fw, normals_deg).reshape(-1, 3)
    vi = f.reshape(-1)
    key = np.concatenate([vi[:, None].astype(np.float64), np.round(cn, 4)], 1)
    uniq, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    pos, nrm, tuv = v[vi[first]], cn[first], uv[vi[first]]
    c, s = xf
    p = (pos - c) * s
    gl = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)
    gn = np.stack([nrm[:, 0], nrm[:, 2], -nrm[:, 1]], 1)
    mat = trimesh.visual.material.PBRMaterial(baseColorTexture=Image.fromarray(tex), metallicFactor=0.0,
                                              roughnessFactor=1.0, doubleSided=False)
    m = trimesh.Trimesh(gl, inv.reshape(-1, 3), vertex_normals=gn,
                        visual=trimesh.visual.TextureVisuals(uv=tuv, material=mat), process=False)
    out.parent.mkdir(parents=True, exist_ok=True)
    m.export(str(out), include_normals=True)
    return {"tris": int(len(f)), "verts": int(len(uniq))}


def samples(v, f, n: int = 300_000, seed: int = 3):
    """Area-weighted surface samples: points and face normals."""
    import numpy as np
    rng = np.random.default_rng(seed)
    t = v[f]
    cr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    a = np.linalg.norm(cr, axis=1)
    fi = rng.choice(len(f), n, p=a / a.sum())
    r1, r2 = rng.random(n), rng.random(n)
    s = np.sqrt(r1)
    b = np.stack([1 - s, s * (1 - r2), s * r2], 1)
    return (t[fi] * b[..., None]).sum(1), cr[fi] / np.maximum(a[fi, None], 1e-12)


# ---------------------------------------------------------------- symmetry, profile, lumpiness

def axis_centre(p, n):
    """Vertical axis position: algebraic circle fit (Kasa) to side samples in 12 height slices, median centre.
    Also returns how far the slice centres wander (a tilted or non-round object shows here)."""
    import numpy as np
    side = np.abs(n[:, 2]) < 0.3
    z = p[side, 2]
    cs = []
    for lo, hi in zip(*(lambda e: (e[:-1], e[1:]))(np.quantile(z, np.linspace(0.05, 0.95, 13)))):
        q = p[side][(z >= lo) & (z < hi)]
        if len(q) < 200:
            continue
        A = np.c_[2 * q[:, 0], 2 * q[:, 1], np.ones(len(q))]
        sol, *_ = np.linalg.lstsq(A, (q[:, :2] ** 2).sum(1), rcond=None)
        cs.append(sol[:2])
    cs = np.array(cs)
    c = np.median(cs, 0)
    return c, float(np.linalg.norm(cs - c, axis=1).max())


def polar(p, c, zc):
    """Each sample in the (r, z) half-plane, as (direction alpha from the polar centre (0, zc), distance d)."""
    import numpy as np
    r = np.hypot(p[:, 0] - c[0], p[:, 1] - c[1])
    dz = p[:, 2] - zc
    return np.arctan2(dz, r), np.hypot(r, dz), np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0])


def analyse(v, f, bins: int = 720) -> dict:
    """Symmetry test and the median radial profile. Lumpiness = each sample's distance from the profile along its
    own polar direction (the surface of revolution through the median), in % of the largest radius."""
    import numpy as np
    from scipy.ndimage import median_filter, gaussian_filter1d
    vw, fw, _ = weld(v, f)
    p, n = samples(vw, fw)
    c, wander = axis_centre(p, n)
    zc = (p[:, 2].min() + p[:, 2].max()) / 2
    al, d, th = polar(p, c, zc)
    k = np.clip(((al + np.pi / 2) / np.pi * bins).astype(int), 0, bins - 1)
    med = np.full(bins, np.nan)
    order = np.argsort(k, kind="stable")
    ks, ds = k[order], d[order]
    starts = np.r_[0, np.nonzero(np.diff(ks))[0] + 1, len(ks)]
    for a, b in zip(starts[:-1], starts[1:]):
        if b - a >= 20:
            med[ks[a]] = np.median(ds[a:b])
    good = np.isfinite(med)
    idx = np.arange(bins)
    med = np.interp(idx, idx[good], med[good])
    med = gaussian_filter1d(median_filter(med, 5, mode="nearest"), 1.0, mode="nearest")
    alc = (idx + 0.5) / bins * np.pi - np.pi / 2
    rmax = float((med * np.cos(alc)).max())
    dev = (d - med[k]) / rmax
    # azimuth coverage on the side band: an open sector (a handle gap, a half-object) fails the test
    side = (np.abs(al) < np.radians(35))
    cover = float((np.bincount(((th[side] + np.pi) / (2 * np.pi) * 72).astype(int) % 72, minlength=72) > 0).mean())
    rms = float(np.sqrt((dev ** 2).mean()))
    wall = np.abs(n[:, 2]) < 0.3       # the side wall alone (what a turntable mostly shows)
    out = {"radial_dev_side_rms_pct": round(100 * float(np.sqrt((dev[wall] ** 2).mean())), 2),
           "radial_dev_side_p95_pct": round(100 * float(np.quantile(np.abs(dev[wall]), 0.95)), 2)}
    out |= {"axis_c": c.tolist(), "axis_wander": round(wander / rmax, 4), "zc": float(zc), "rmax": rmax,
           "radial_dev_rms_pct": round(100 * rms, 2), "radial_dev_p95_pct": round(100 * float(np.quantile(np.abs(dev), 0.95)), 2),
           "radial_dev_out_p99": float(np.quantile(dev, 0.99) * rmax), "radial_dev_in_p99": float(-np.quantile(dev, 0.01) * rmax),
           "azimuth_cover": round(cover, 3)}
    out["symmetric"] = bool(rms < SYM_MAX_DEV and cover >= SYM_MIN_COVER and out["axis_wander"] < 0.05)
    out["profile_alpha"], out["profile_d"] = alc.tolist(), med.tolist()
    return out


def lumpiness(v, f, ref: dict | None = None) -> dict:
    """radial_dev of a mesh against its own median profile (ref=None) or against a given analyse() result."""
    a = analyse(v, f) if ref is None else ref
    return {k: a[k] for k in ("radial_dev_rms_pct", "radial_dev_p95_pct", "radial_dev_side_rms_pct", "radial_dev_side_p95_pct")}


# ---------------------------------------------------------------- (i) generic: feature-preserving smoothing

def taubin(v, f, iters: int = 40, lam: float = 0.5, mu: float = -0.53, crease_deg: float = 50.0):
    """Taubin smoothing (shrink-free Laplacian) on the welded surface; crease and boundary vertices pinned.
    Returns the new positions for the unwelded vertex array (UVs and faces unchanged)."""
    import numpy as np
    import trimesh
    from scipy.sparse import coo_matrix, diags
    vw, fw, inv = weld(v, f)
    m = trimesh.Trimesh(vw, fw, process=False)
    pin = np.zeros(len(vw), bool)
    ang = m.face_adjacency_angles
    pin[m.face_adjacency_edges[ang > np.radians(crease_deg)].ravel()] = True
    e = np.sort(m.edges, axis=1)
    ue, cnt = np.unique(e, axis=0, return_counts=True)
    pin[ue[cnt == 1].ravel()] = True                      # open boundary
    rows = np.r_[ue[:, 0], ue[:, 1]]
    cols = np.r_[ue[:, 1], ue[:, 0]]
    A = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(vw), len(vw))).tocsr()
    deg = np.asarray(A.sum(1)).ravel()
    W = diags(1 / np.maximum(deg, 1)) @ A
    x = vw.copy()
    free = ~pin
    for _ in range(iters):
        for k in (lam, mu):
            x[free] += k * (W @ x - x)[free]
    return x[inv], {"pinned": round(float(pin.mean()), 4), "iters": iters, "crease_deg": crease_deg}


# ---------------------------------------------------------------- (ii) shape-aware: surface of revolution

def rdp(pts, tol):
    """Douglas-Peucker on a 2D polyline (keeps corners, drops points on straight runs)."""
    import numpy as np
    keep = np.zeros(len(pts), bool)
    keep[[0, -1]] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        ab = pts[b] - pts[a]
        L = np.linalg.norm(ab) + 1e-12
        rel = pts[a + 1:b] - pts[a]
        dist = np.abs(ab[0] * rel[:, 1] - ab[1] * rel[:, 0]) / L
        i = int(np.argmax(dist))
        if dist[i] > tol:
            keep[a + 1 + i] = True
            stack += [(a, a + 1 + i), (a + 1 + i, b)]
    return pts[keep]


def profile_polyline(a: dict, tol: float = 0.0015, max_seg: float = 0.03):
    """analyse() profile -> (r, z) polyline from the bottom centre to the top centre, simplified (RDP) and then
    re-split so no segment is longer than max_seg (keeps the texel/vertex spacing even for the bake)."""
    import numpy as np
    al, d = np.array(a["profile_alpha"]), np.array(a["profile_d"])
    pts = np.c_[d * np.cos(al), a["zc"] + d * np.sin(al)]
    pts = np.r_[[[0.0, pts[0, 1]]], pts, [[0.0, pts[-1, 1]]]]
    pts[:, 0] = np.maximum(pts[:, 0], 0)
    pts = rdp(pts, tol)
    out = [pts[0]]
    for q in pts[1:]:
        k = int(np.ceil(np.linalg.norm(q - out[-1]) / max_seg))
        out += [out[-1] + (q - out[-1]) * (j / k) for j in range(1, k + 1)]
    return np.array(out)


def lathe_mesh(prof, c, n_theta: int = 128):
    """Revolve the (r, z) polyline about the vertical axis at c. Analytic UVs:
      side band  u = azimuth (seam at the back, -X; front +X at u = 0.5), v in [0.5, 1] by arc length (top = 1)
      top cap    disc centred (0.25, 0.25), radius 0.245, by arc length from the centre; front at the image bottom
      bottom cap disc centred (0.75, 0.25), same
    Every ring is duplicated where it changes UV chart, so charts never share UVs."""
    import numpy as np
    seg = np.diff(prof, axis=0)
    s = np.r_[0, np.cumsum(np.linalg.norm(seg, axis=1))]
    tn = seg / np.linalg.norm(seg, axis=1, keepdims=True)
    nz = -tn[:, 0]                       # outward normal z of each segment (normal = (tz, -tr) rotated)
    i_b = 0
    while i_b < len(seg) and nz[i_b] < -CAP_NZ:
        i_b += 1
    i_t = len(seg)
    while i_t > 0 and nz[i_t - 1] > CAP_NZ:
        i_t -= 1
    # charts: bottom = rings 0..i_b, side = rings i_b..i_t, top = rings i_t..end
    th = np.linspace(-np.pi, np.pi, n_theta + 1)
    V, UV, F = [], [], []

    def ring_grid(r0, r1, uvf):
        base = len(V)
        for i in range(r0, r1 + 1):
            for j, t in enumerate(th):
                r, z = prof[i]
                V.append((c[0] + r * np.cos(t), c[1] + r * np.sin(t), z))
                UV.append(uvf(i, t))
        w = len(th)
        for i in range(r1 - r0):
            for j in range(n_theta):
                a0, a1 = base + i * w + j, base + i * w + j + 1
                b0, b1 = a0 + w, a1 + w
                F.extend([(a0, a1, b1), (a0, b1, b0)])

    sb, st, se = s[i_b], s[i_t], s[-1]
    if i_b > 0:
        ring_grid(0, i_b, lambda i, t: (0.75 + 0.245 * (s[i] / sb) * np.sin(t), 0.25 + 0.245 * (s[i] / sb) * np.cos(t)))
    ring_grid(i_b, i_t, lambda i, t: ((t + np.pi) / (2 * np.pi), 0.5 + 0.495 * (s[i] - sb) / max(st - sb, 1e-9) + 0.0025))
    if i_t < len(prof) - 1:
        ring_grid(i_t, len(prof) - 1, lambda i, t: (0.25 + 0.245 * ((se - s[i]) / (se - st)) * np.sin(t),
                                                    0.25 - 0.245 * ((se - s[i]) / (se - st)) * np.cos(t)))
    V, UV, F = np.array(V), np.array(UV), np.array(F, np.int64)
    t = V[F]
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    F = F[area > 1e-12]
    # outward winding: flip if the mean face normal points toward the axis
    t = V[F]
    fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    cen = t.mean(1)
    radial = np.c_[cen[:, 0] - c[0], cen[:, 1] - c[1], cen[:, 2] - (prof[:, 1].min() + prof[:, 1].max()) / 2]
    if (fn * radial).sum() < 0:
        F = F[:, ::-1]
    return V, F, UV, {"rings": len(prof), "bottom_rings": i_b, "top_rings": len(prof) - 1 - i_t, "n_theta": n_theta}


def bake(hi_glb: Path, lo_glb: Path, out_png: Path, size: int, extrusion: float, max_ray: float, log: Path):
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w", encoding="utf-8") as fh:
        hi_glb, lo_glb, out_png = (Path(x).resolve() for x in (hi_glb, lo_glb, out_png))
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", __file__, "--", "bake", str(hi_glb),
                            str(lo_glb), str(out_png), str(size), f"{extrusion:.6f}", f"{max_ray:.6f}"],
                           stdout=fh, stderr=subprocess.STDOUT, creationflags=0x08000000)
    if r.returncode or not out_png.exists():
        raise SystemExit(f"bake failed, see {log}")


def lathe(raw: Path, out: Path, size_m: float = 0.12, tex_px: int = 2048, n_theta: int = 128) -> dict:
    import numpy as np
    from PIL import Image
    m = load(raw)
    a = analyse(m["v"], m["f"])
    rep = {k: a[k] for k in a if not k.startswith("profile_")}
    print(f"[lathe] {raw.name}: symmetric {a['symmetric']} dev rms {a['radial_dev_rms_pct']}% "
          f"p95 {a['radial_dev_p95_pct']}% cover {a['azimuth_cover']} wander {a['axis_wander']}", flush=True)
    if not a["symmetric"]:
        rep["skipped"] = "not rotationally symmetric: use smooth"
        return rep
    xf = game_xf(m["v"], size_m)
    out.mkdir(parents=True, exist_ok=True)
    export(m["v"], m["f"], m["uv"], m["tex"], out / "raw.glb", xf, normals_deg=180)
    prof = profile_polyline(a)
    V, F, UV, info = lathe_mesh(prof, np.array(a["axis_c"]), n_theta)
    rep.update(info)
    grey = np.full((tex_px, tex_px, 3), 128, np.uint8)
    rep["mesh"] = export(V, F, UV, grey, out / "lathe_untextured.glb", xf)
    # the raw surface lies within [-in_p99, +out_p99] of the lathe: start the bake rays just outside the outer lumps
    ext = (a["radial_dev_out_p99"] * 1.5 + 0.01) * xf[1]
    ray = ext + (a["radial_dev_in_p99"] * 1.5 + 0.01) * xf[1]
    rep["bake"] = {"cage_extrusion_m": round(ext, 5), "max_ray_m": round(ray, 5), "tex_px": tex_px}
    bake(out / "raw.glb", out / "lathe_untextured.glb", out / "lathe_bake.png", tex_px, ext, ray, out / "bake.log")
    tex = np.asarray(Image.open(out / "lathe_bake.png").convert("RGB"))
    export(V, F, UV, tex, out / "lathe.glb", xf)
    rep["after"] = lumpiness(V, F)
    rep["profile_rz"] = prof.round(5).tolist()
    (out / "lathe.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(f"[lathe] -> {out / 'lathe.glb'}  {info}  after {rep['after']}", flush=True)
    return rep


def smooth(raw: Path, out: Path, size_m: float = 0.12, iters: int = 40) -> dict:
    m = load(raw)
    v2, info = taubin(m["v"], m["f"], iters)
    xf = game_xf(m["v"], size_m)
    info["mesh"] = export(v2, m["f"], m["uv"], m["tex"], out, xf, normals_deg=180)
    return info


# ---------------------------------------------------------------- Blender side (bake)

def blender_bake(hi_path, lo_path, out_png, size, extrusion, max_ray):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)

    def imp(path):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        obj = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
        for o in bpy.context.scene.objects:
            o.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        return obj

    def emission(name, image):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(em.outputs[0], out.inputs[0])
        if image is not None:
            tx = nt.nodes.new("ShaderNodeTexImage")
            tx.image = image
            tx.interpolation = "Linear"
            nt.links.new(tx.outputs[0], em.inputs[0])
        return m

    hi = imp(hi_path)
    lo = imp(lo_path)
    img_hi = [n.image for mt in hi.data.materials for n in mt.node_tree.nodes if n.type == "TEX_IMAGE" and n.image][0]
    hi.data.materials.clear()
    hi.data.materials.append(emission("M_hi", img_hi))
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception as e:
        print("[bake] GPU setup failed, CPU", e)
    sc.view_settings.view_transform = "Standard"
    img = bpy.data.images.new("bake", size, size, alpha=False)
    img.colorspace_settings.name = "sRGB"
    mat = emission("M_lo", None)
    lo.data.materials.clear()
    lo.data.materials.append(mat)
    tn = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tn.image = img
    mat.node_tree.nodes.active = tn
    for o in sc.objects:
        o.select_set(False)
    hi.select_set(True)
    lo.select_set(True)
    bpy.context.view_layer.objects.active = lo
    sc.render.bake.use_selected_to_active = True
    sc.render.bake.cage_extrusion = extrusion
    sc.render.bake.max_ray_distance = max_ray
    sc.render.bake.margin = 16
    sc.render.bake.margin_type = "EXTEND"
    sc.cycles.samples = 4
    bpy.ops.object.bake(type="EMIT")
    img.filepath_raw = out_png
    img.file_format = "PNG"
    img.save()
    print("[bake] ok", out_png, flush=True)


def main():
    try:
        import bpy  # noqa: F401  (inside Blender: the bake step only)
        a = sys.argv[sys.argv.index("--") + 1:]
        if a[0] == "bake":
            blender_bake(a[1], a[2], a[3], int(a[4]), float(a[5]), float(a[6]))
        return
    except ImportError:
        pass
    sys.path.insert(0, str(HERE))
    a = sys.argv[1:]

    def opt(name, default, cast=float):
        return cast(a[a.index(name) + 1]) if name in a else default
    if a[0] == "analyse":
        m = load(Path(a[1]))
        r = analyse(m["v"], m["f"])
        print(json.dumps({k: r[k] for k in r if not k.startswith("profile_")}, indent=1))
    elif a[0] == "smooth":
        print(json.dumps(smooth(Path(a[1]), Path(a[2]), opt("--size", 0.12), opt("--iters", 40, int))))
    elif a[0] == "lathe":
        lathe(Path(a[1]), Path(a[2]), opt("--size", 0.12), opt("--tex", 2048, int))


if __name__ == "__main__":
    main()
