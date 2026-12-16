# Template: Design Philosophy & Rationale

A skeleton, not a form. Use the parts that apply, in an order that tells the project's story; rename headings into
questions this project's reader would ask. Section numbers run through the whole document (01, 02, ...) and each
section has an anchor (`<a id="s07"></a>`) so other documents can link to it and agents can grep it. The document is
written in Chinese (written register); the guidance below is for the agent.

## Front matter

```markdown
# <項目名>｜我們為甚麼這樣設計

**Design Philosophy & Rationale　設計理念、決策過程與工程取捨**

<版本>　·　<日期>　·　<讀者，例如：產品負責人研讀本、接手的 agent>　·　<資料截至甚麼時候>

> <一句貫穿全書的核心問題。最好是 Nelson 自己問過的那句，原話或忠實意譯。>

<一兩段：這份文件從哪個問題出發，「我們」指誰，誰尚未參與。>

## 先讀這一節｜產品的承諾與證據
<三至五段粗體開頭的要點：產品想取代甚麼工作、最重要的取捨、架構最重要的想法、今天能負責任地說甚麼。
可加一張「最常被引用的結果｜它回答了甚麼｜它留下的問題」表。>

### 閱讀路線
| 想回答的問題 | 建議閱讀 |
<十節以後才需要。>

### 這份母稿如何區分證據
<定義本文使用的狀態標籤（見 writing-guide.md「Status labels」），以及早期文件、事後解讀如何處理。>
```

## The eight parts

Each part is a `##` heading; each topic inside is a numbered `###` section that ends with a source line
(`依據　[試驗 X](trials/x.md) · [決策紀錄](../DECISIONS.md) · 本次討論，<日期>`).

| Part | Holds | Typical section questions |
|---|---|---|
| A 起源與問題定義 | Where the project came from, the first pain, what users literally asked for, how we later re-understood the real problem, why it is worth building, why existing tools or alternatives fall short, what success and failure mean | 從一句「<原始需求>」到<真正的問題> · 兩種失敗，哪一種代價更大？ · 為甚麼不直接用<現成方案>？ |
| B 設計理念與核心原則 | The beliefs that drive the design, which are non-negotiable, which conflict and how conflicts are resolved, Nelson's design preferences and why, the split of responsibility between people, deterministic code and AI | 這些原則衝突時先保護甚麼？（原則｜實際選擇｜願意承擔的代價） |
| C 架構與設計理由 | Why this architecture, why each major layer, boundary and contract exists, architectures considered, what the design solves and what limits it adds, what is there for replaceability, testability or scale | 為甚麼把<A>與<B>分開？ · 跟一個例子走完全程（每一站：發生甚麼、上一站成功後這裏仍會怎樣錯） |
| D 重要決策與取捨 | Product, technical, process and scope decisions, adopted, rejected, deferred and reversed; what changed our position; constraint-driven compromises; when to revisit | One section per hard question, seven-element narrative |
| E 實驗、探索與發現 | Hypotheses, why each experiment, its design, sample and pass criteria, results, surprises, failures, wrong attributions, how it changed the design, why some experiments were stopped | 一次差點把<甲>誤判為<乙>的試驗 · 一次分數上升，多少應記在改動帳上？ |
| F AI 行為設計（AI 項目才需要） | Why each important prompt, steering rule, guardrail or verification exists and the case that triggered it, model error types and how we handled them, what is left to AI, code or people and why, which limits may fade with stronger models, which principles stay regardless | AI 判斷指引從哪些錯誤而來？（最初觀察｜容易多走的一步｜應停下來問甚麼） |
| G 評估與量度理念 | What we really want to measure, metric definitions (numerator, denominator, benchmark), how ground truth is built and its limits, whether we may be optimising the wrong thing, the real cost of each error type, which results are comparable, what the evidence can and cannot prove, the gap between technical scores and user value | 先把分母問清楚 · 這個分數回答了甚麼，沒有回答甚麼？ |
| H 限制、經驗與未決問題 | Known implementation gaps, data, cost and dependency limits, fundamental limits, unverified assumptions, open disputes, lessons for the next product, what we would keep or rethink if starting today | 我們究竟證明了甚麼？ · 回到原來的問題 |

Add a closing part, **帶到下一版的原則**, once the body has more than a handful of sections: one table row per
principle (principle, the case that prompted it, status: approved or retrospective synthesis, link to the section),
grouped by theme, with **no fixed number**; it grows as principles are found. It collects what is scattered through
the body and adds nothing new; it is what survives a full rewrite.

Parts need not appear in this order or under these names. A project told best as a story may run A, B, C, then a
part per major question, then G and H.

## Appendix (once the body is large)

```markdown
## 附錄　給下一次討論保留的線索
### A　哪些事情改變了原來的方向？
| 時間 | 當時的疑問及選擇 | 後來看來最重要的一點 |
<短時間線，每行連到原始紀錄。沒有紀錄的日子不推斷。>

### B　可獨立取用的決策與反例
| 問題 | 曾考慮的做法與選擇理由 | 甚麼證據會令我們重新考慮？ |

### C　仍在討論、未成決定的問題
| 問題 | 目前各方的看法與理由 | 需要甚麼才能決定 | 最後討論日期 |

### D　向不同讀者解釋時可從哪裏開始
| 讀者 | 可抽出的章節 | 最值得讓對方回答的一條問題 |

### E　名詞及記錄邊界
<術語定義；本稿依據的版本（commit）、資料範圍、沒有重新核實的部分。>
```

Appendix C is where unresolved but important discussions live until they become decisions; when one is decided,
move its reasoning into the body section that owns the question and leave a one-line pointer.
