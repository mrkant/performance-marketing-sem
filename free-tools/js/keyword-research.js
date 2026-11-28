/**
 * Free Keyword Research — client-side idea generator
 * Namespace: window.STH.KeywordResearch
 *
 * Generates variations, long-tails, questions, intent groups,
 * blog titles and FAQ ideas from a seed keyword.
 * No search volume / CPC / difficulty inventing.
 * Supports localStorage saved lists + CSV export.
 */
(function () {
  "use strict";

  const STH = window.STH || {};
  window.STH = STH;
  STH.KeywordResearch = STH.KeywordResearch || {};

  /* ---------- Language packs ---------- */
  const LANG_PACKS = {
    en: {
      name: "English",
      alphabet: "abcdefghijklmnopqrstuvwxyz".split(""),
      prefixes: [
        "best", "top", "how to", "what is", "why", "guide to", "complete",
        "ultimate", "easy", "simple", "advanced", "free", "cheap", "affordable",
        "professional", "online", "local", "near me", "for beginners", "for experts"
      ],
      suffixes: [
        "guide", "tips", "examples", "tools", "software", "services", "agency",
        "cost", "price", "pricing", "benefits", "advantages", "disadvantages",
        "vs", "alternatives", "review", "reviews", "comparison", "checklist",
        "template", "templates", "strategy", "strategies", "best practices",
        "tutorial", "course", "training", "certification", "jobs", "salary",
        "near me", "in 2025", "in 2026", "for small business", "for startups"
      ],
      questionStarters: [
        "what is", "what are", "how to", "how do i", "how does", "why is",
        "why do", "when should", "when to", "where to", "which", "who",
        "can i", "should i", "do i need", "is it worth", "how much does",
        "how long does", "what are the benefits of", "what is the difference between"
      ],
      intentModifiers: {
        informational: [
          "what is", "how to", "guide", "tutorial", "explained", "meaning",
          "definition", "examples", "types of", "benefits of", "why"
        ],
        navigational: [
          "login", "official", "website", "portal", "app", "download",
          "account", "sign in", "customer service", "contact"
        ],
        commercial: [
          "best", "top", "review", "reviews", "comparison", "vs", "alternative",
          "alternatives", "compare", "which is better", "pros and cons"
        ],
        transactional: [
          "buy", "price", "cost", "pricing", "cheap", "discount", "deal",
          "coupon", "order", "subscribe", "hire", "get started", "free trial",
          "pricing plans", "near me"
        ]
      },
      blogTemplates: [
        "The Complete Guide to {kw}",
        "How to Master {kw} in 2026",
        "{kw}: What It Is and Why It Matters",
        "10 Practical Tips for Better {kw}",
        "{kw} Best Practices for Marketers",
        "A Beginner’s Guide to {kw}",
        "Common {kw} Mistakes and How to Avoid Them",
        "How We Improved Results with {kw}",
        "{kw} vs Alternatives: Which Should You Choose?",
        "Step-by-Step {kw} Checklist"
      ],
      faqTemplates: [
        "What is {kw}?",
        "How does {kw} work?",
        "Why is {kw} important?",
        "How much does {kw} cost?",
        "What are the benefits of {kw}?",
        "How do I get started with {kw}?",
        "What are common {kw} mistakes?",
        "Is {kw} worth it?",
        "How long does {kw} take?",
        "What tools do I need for {kw}?"
      ],
      topicTemplates: [
        "{kw} strategy",
        "{kw} for beginners",
        "{kw} case studies",
        "{kw} tools and software",
        "{kw} metrics and KPIs",
        "{kw} trends",
        "{kw} implementation checklist",
        "{kw} common challenges",
        "Measuring ROI of {kw}",
        "{kw} team structure and skills"
      ],
      longPatterns: function (s) {
        return [
          "how to improve " + s,
          "best practices for " + s,
          "step by step " + s + " guide",
          s + " for small businesses",
          "common " + s + " mistakes to avoid",
          "how to measure " + s + " success",
          s + " checklist for 2026",
          "affordable " + s + " solutions",
          s + " tools comparison",
          "what makes a good " + s + " strategy"
        ];
      },
      relatedMods: [
        "strategy", "tactics", "framework", "process", "workflow",
        "automation", "analytics", "reporting", "optimization", "audit",
        "consultant", "freelancer", "agency", "platform", "software",
        "roi", "kpi", "metrics", "dashboard", "playbook"
      ],
      extraVariations: function (s) {
        return [
          s + " for beginners",
          s + " for business",
          s + " strategy",
          s + " tips",
          s + " tools"
        ];
      },
      disclaimer:
        "These are generated keyword ideas based on linguistic patterns. " +
        "They are NOT real search volume, CPC or difficulty data. " +
        "Validate demand with your preferred keyword research platform before prioritising content or campaigns."
    },

    ja: {
      name: "日本語",
      alphabet: "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん".split(""),
      prefixes: [
        "おすすめ", "人気", "ベスト", "トップ", "始め方", "やり方", "方法", "とは", "意味",
        "完全", "初心者向け", "上級者向け", "無料", "安い", "プロ向け", "オンライン",
        "地元", "近く", "簡単", "効果的"
      ],
      suffixes: [
        "ガイド", "方法", "コツ", "例", "ツール", "ソフト", "サービス", "会社", "代理店",
        "費用", "料金", "価格", "メリット", "デメリット", "比較", "レビュー", "口コミ",
        "チェックリスト", "テンプレート", "戦略", "事例", "チュートリアル", "講座",
        "求人", "年収", "2025", "2026", "中小企業向け", "スタートアップ向け"
      ],
      questionStarters: [
        "とは", "とは何", "やり方は", "どうやる", "なぜ", "いつ", "どこで", "どれ",
        "誰が", "できるか", "すべきか", "必要か", "価値はあるか", "いくらかかる",
        "どれくらいかかる", "メリットは", "違いは"
      ],
      intentModifiers: {
        informational: [
          "とは", "意味", "方法", "やり方", "ガイド", "解説", "例", "種類", "メリット", "なぜ"
        ],
        navigational: [
          "ログイン", "公式", "サイト", "アプリ", "ダウンロード", "アカウント", "問い合わせ", "サポート"
        ],
        commercial: [
          "おすすめ", "人気", "ベスト", "比較", "レビュー", "口コミ", "違い", "代替", "どっちがいい"
        ],
        transactional: [
          "購入", "買う", "料金", "価格", "費用", "安い", "割引", "クーポン", "申し込み",
          "無料トライアル", "見積もり", "近く"
        ]
      },
      blogTemplates: [
        "{kw}の完全ガイド",
        "2026年に{kw}をマスターする方法",
        "{kw}とは？意味と重要性を解説",
        "{kw}を改善する10の実践的なコツ",
        "マーケターのための{kw}ベストプラクティス",
        "初心者向け{kw}入門",
        "{kw}でよくある失敗と回避法",
        "{kw}で成果を出した事例",
        "{kw}と代替手段の比較：どちらを選ぶべきか",
        "{kw}チェックリスト（ステップバイステップ）"
      ],
      faqTemplates: [
        "{kw}とは何ですか？",
        "{kw}はどのように機能しますか？",
        "なぜ{kw}が重要なのですか？",
        "{kw}の費用はいくらですか？",
        "{kw}のメリットは何ですか？",
        "{kw}を始めるにはどうすればよいですか？",
        "{kw}でよくある失敗は？",
        "{kw}は価値がありますか？",
        "{kw}にはどれくらい時間がかかりますか？",
        "{kw}に必要なツールは？"
      ],
      topicTemplates: [
        "{kw}戦略",
        "初心者向け{kw}",
        "{kw}事例集",
        "{kw}ツールとソフトウェア",
        "{kw}の指標とKPI",
        "{kw}のトレンド",
        "{kw}導入チェックリスト",
        "{kw}のよくある課題",
        "{kw}のROI測定",
        "{kw}チーム構成とスキル"
      ],
      longPatterns: function (s) {
        return [
          s + "を改善する方法",
          s + "のベストプラクティス",
          s + "のステップバイステップガイド",
          "中小企業向け" + s,
          s + "でよくある失敗を避ける方法",
          s + "の成果を測る方法",
          "2026年" + s + "チェックリスト",
          "手頃な" + s + "ソリューション",
          s + "ツール比較",
          "良い" + s + "戦略とは"
        ];
      },
      relatedMods: [
        "戦略", "戦術", "フレームワーク", "プロセス", "ワークフロー",
        "自動化", "分析", "レポーティング", "最適化", "監査",
        "コンサルタント", "フリーランス", "代理店", "プラットフォーム", "ソフトウェア",
        "ROI", "KPI", "指標", "ダッシュボード", "プレイブック"
      ],
      extraVariations: function (s) {
        return [
          "初心者向け" + s,
          "ビジネス向け" + s,
          s + "戦略",
          s + "のコツ",
          s + "ツール"
        ];
      },
      disclaimer:
        "これらは言語パターンに基づいて生成されたキーワードアイデアです。" +
        "実際の検索ボリューム・CPC・難易度データではありません。" +
        "コンテンツや広告に投資する前に、信頼できるキーワード調査ツールで需要を確認してください。"
    },

    ko: {
      name: "한국어",
      alphabet: "가나다라마바사아자차카타파하".split(""),
      prefixes: [
        "최고의", "인기", "베스트", "탑", "하는 방법", "이란", "의미", "완전",
        "초보자용", "고급자용", "무료", "저렴한", "전문", "온라인", "근처",
        "쉬운", "효과적인", "추천"
      ],
      suffixes: [
        "가이드", "방법", "팁", "예시", "도구", "소프트웨어", "서비스", "대행사",
        "비용", "가격", "요금", "장점", "단점", "비교", "리뷰", "후기",
        "체크리스트", "템플릿", "전략", "사례", "튜토리얼", "강의",
        "채용", "연봉", "2025", "2026", "중소기업용", "스타트업용"
      ],
      questionStarters: [
        "이란", "무엇인가", "어떻게", "왜", "언제", "어디서", "어떤", "누가",
        "할 수 있나", "해야 하나", "필요한가", "가치가 있나", "비용은",
        "얼마나 걸리나", "장점은", "차이는"
      ],
      intentModifiers: {
        informational: [
          "이란", "의미", "방법", "가이드", "설명", "예시", "종류", "장점", "왜"
        ],
        navigational: [
          "로그인", "공식", "사이트", "앱", "다운로드", "계정", "문의", "고객센터"
        ],
        commercial: [
          "추천", "인기", "베스트", "비교", "리뷰", "후기", "차이", "대안", "어느 것이 나은"
        ],
        transactional: [
          "구매", "사다", "가격", "비용", "요금", "저렴", "할인", "쿠폰", "신청",
          "무료 체험", "견적", "근처"
        ]
      },
      blogTemplates: [
        "{kw} 완벽 가이드",
        "2026년에 {kw} 마스터하는 방법",
        "{kw}란? 의미와 중요성 해설",
        "{kw}를 개선하는 10가지 실용 팁",
        "마케터를 위한 {kw} 베스트 프랙티스",
        "초보자를 위한 {kw} 입문",
        "{kw}에서 자주 하는 실수와 피하는 법",
        "{kw}로 성과를 낸 사례",
        "{kw}와 대안 비교: 무엇을 선택해야 할까",
        "{kw} 체크리스트 (단계별)"
      ],
      faqTemplates: [
        "{kw}란 무엇인가요?",
        "{kw}는 어떻게 작동하나요?",
        "왜 {kw}가 중요한가요?",
        "{kw} 비용은 얼마인가요?",
        "{kw}의 장점은 무엇인가요?",
        "{kw}를 시작하려면 어떻게 해야 하나요?",
        "{kw}에서 흔한 실수는?",
        "{kw}는 가치가 있나요?",
        "{kw}에는 얼마나 시간이 걸리나요?",
        "{kw}에 필요한 도구는?"
      ],
      topicTemplates: [
        "{kw} 전략",
        "초보자를 위한 {kw}",
        "{kw} 사례 모음",
        "{kw} 도구와 소프트웨어",
        "{kw} 지표와 KPI",
        "{kw} 트렌드",
        "{kw} 도입 체크리스트",
        "{kw}의 흔한 과제",
        "{kw} ROI 측정",
        "{kw} 팀 구성과 스킬"
      ],
      longPatterns: function (s) {
        return [
          s + "를 개선하는 방법",
          s + " 베스트 프랙티스",
          s + " 단계별 가이드",
          "중소기업용 " + s,
          s + "에서 흔한 실수를 피하는 방법",
          s + " 성과를 측정하는 방법",
          "2026년 " + s + " 체크리스트",
          "저렴한 " + s + " 솔루션",
          s + " 도구 비교",
          "좋은 " + s + " 전략이란"
        ];
      },
      relatedMods: [
        "전략", "전술", "프레임워크", "프로세스", "워크플로",
        "자동화", "분석", "리포팅", "최적화", "감사",
        "컨설턴트", "프리랜서", "대행사", "플랫폼", "소프트웨어",
        "ROI", "KPI", "지표", "대시보드", "플레이북"
      ],
      extraVariations: function (s) {
        return [
          "초보자용 " + s,
          "비즈니스용 " + s,
          s + " 전략",
          s + " 팁",
          s + " 도구"
        ];
      },
      disclaimer:
        "이 결과는 언어 패턴을 기반으로 생성된 키워드 아이디어입니다. " +
        "실제 검색량·CPC·난이도 데이터가 아닙니다. " +
        "콘텐츠나 광고에 투자하기 전에 신뢰할 수 있는 키워드 조사 도구로 수요를 확인하세요."
    }
  };

  /* ---------- Helpers ---------- */
  function cleanSeed(seed, lang) {
    lang = lang || "en";
    let s = (seed || "").trim();
    if (lang === "en") {
      s = s
        .toLowerCase()
        .replace(/[^\w\s\-']/g, " ")
        .replace(/\s+/g, " ")
        .trim();
    } else {
      // Keep CJK characters; only collapse whitespace and strip most punctuation
      s = s
        .replace(/[^\w\s\-'\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]/g, " ")
        .replace(/\s+/g, " ")
        .trim();
    }
    return s;
  }

  function titleCase(str) {
    return str.replace(/\b\w/g, function (c) {
      return c.toUpperCase();
    });
  }

  function unique(arr) {
    const seen = Object.create(null);
    return arr.filter(function (item) {
      const k = item.toLowerCase();
      if (seen[k]) return false;
      seen[k] = true;
      return true;
    });
  }

  function classifyIntent(phrase, pack) {
    const p = phrase.toLowerCase();
    const mods = (pack && pack.intentModifiers) || LANG_PACKS.en.intentModifiers;
    let scores = { informational: 0, navigational: 0, commercial: 0, transactional: 0 };
    Object.keys(mods).forEach(function (intent) {
      mods[intent].forEach(function (mod) {
        if (p.indexOf(mod.toLowerCase()) !== -1) scores[intent] += 1;
      });
    });
    if (scores.informational === 0 && scores.navigational === 0 &&
        scores.commercial === 0 && scores.transactional === 0) {
      scores.informational = 1;
    }
    let best = "informational";
    let max = -1;
    Object.keys(scores).forEach(function (k) {
      if (scores[k] > max) {
        max = scores[k];
        best = k;
      }
    });
    return best;
  }

  function generateFromSeed(seed, options) {
    options = options || {};
    const lang = options.language || "en";
    const country = options.country || "us";
    const pack = LANG_PACKS[lang] || LANG_PACKS.en;

    const s = cleanSeed(seed, lang);
    if (!s || s.length < 2) {
      return { error: "Enter a seed keyword of at least 2 characters." };
    }

    const variations = [];
    const longTails = [];
    const questions = [];
    const alpha = [];
    const related = [];

    // Prefix + seed (space for Latin; no space for CJK when natural)
    const joiner = (lang === "en") ? " " : "";
    pack.prefixes.forEach(function (pre) {
      if (lang === "en") {
        variations.push(pre + " " + s);
      } else {
        variations.push(pre + s);
        variations.push(s + pre);
      }
    });

    pack.suffixes.forEach(function (suf) {
      if (lang === "en") {
        variations.push(s + " " + suf);
      } else {
        variations.push(s + suf);
      }
    });

    if (lang === "en") {
      if (!s.endsWith("s")) variations.push(s + "s");
      if (!s.endsWith("ing")) variations.push(s + "ing");
    }
    if (pack.extraVariations) {
      pack.extraVariations(s).forEach(function (v) {
        variations.push(v);
      });
    }

    // Long-tails
    const longPatterns = pack.longPatterns ? pack.longPatterns(s) : [];
    longPatterns.forEach(function (p) {
      longTails.push(p);
    });

    // Questions
    pack.questionStarters.forEach(function (q) {
      if (lang === "en") {
        questions.push(q + " " + s);
      } else {
        questions.push(s + q);
        questions.push(q + s);
      }
    });

    // Alphabetical / kana / hangul starters
    (pack.alphabet || []).forEach(function (letter) {
      if (lang === "en") {
        alpha.push(s + " " + letter);
        alpha.push(letter + " " + s);
      } else {
        alpha.push(s + letter);
        alpha.push(letter + s);
      }
    });

    // Related
    (pack.relatedMods || []).forEach(function (m) {
      if (lang === "en") {
        related.push(s + " " + m);
      } else {
        related.push(s + m);
      }
    });

    const allRaw = unique(
      variations.concat(longTails).concat(questions).concat(alpha).concat(related)
    );

    const items = allRaw.map(function (phrase, idx) {
      const intent = classifyIntent(phrase, pack);
      const wordCount = phrase.split(/\s+/).length;
      let type = "variation";
      if (questions.indexOf(phrase) !== -1) type = "question";
      else if (longTails.indexOf(phrase) !== -1 || wordCount >= 4) type = "long-tail";
      else if (alpha.indexOf(phrase) !== -1) type = "alphabetical";
      else if (related.indexOf(phrase) !== -1) type = "related";

      return {
        id: "kw-" + idx,
        keyword: phrase,
        intent: intent,
        type: type,
        words: wordCount
      };
    });

    const displaySeed = (lang === "en") ? titleCase(s) : s;
    const blogTitles = (pack.blogTemplates || []).map(function (t) {
      return t.replace(/\{kw\}/g, displaySeed);
    });
    const faqQuestions = (pack.faqTemplates || []).map(function (t) {
      return t.replace(/\{kw\}/g, s);
    });
    const topics = (pack.topicTemplates || []).map(function (t) {
      return t.replace(/\{kw\}/g, s);
    });

    const clusters = {
      informational: [],
      navigational: [],
      commercial: [],
      transactional: []
    };
    items.forEach(function (item) {
      if (clusters[item.intent]) clusters[item.intent].push(item);
    });

    return {
      seed: s,
      language: lang,
      country: country,
      generatedAt: new Date().toISOString(),
      items: items,
      clusters: clusters,
      blogTitles: blogTitles,
      faqQuestions: faqQuestions,
      topics: topics,
      disclaimer: pack.disclaimer || LANG_PACKS.en.disclaimer
    };
  }

  /* ---------- UI state ---------- */
  let currentData = null;
  let activeFilter = "all";
  let activeIntent = "all";
  let sortMode = "alpha";

  function getFilteredItems() {
    if (!currentData) return [];
    let list = currentData.items.slice();

    if (activeFilter !== "all") {
      list = list.filter(function (i) {
        return i.type === activeFilter;
      });
    }
    if (activeIntent !== "all") {
      list = list.filter(function (i) {
        return i.intent === activeIntent;
      });
    }

    if (sortMode === "alpha") {
      list.sort(function (a, b) {
        return a.keyword.localeCompare(b.keyword);
      });
    } else if (sortMode === "words") {
      list.sort(function (a, b) {
        return a.words - b.words || a.keyword.localeCompare(b.keyword);
      });
    } else if (sortMode === "intent") {
      list.sort(function (a, b) {
        return a.intent.localeCompare(b.intent) || a.keyword.localeCompare(b.keyword);
      });
    }
    return list;
  }

  function renderResults() {
    const container = document.getElementById("sth-kw-results");
    if (!container || !currentData) return;

    const items = getFilteredItems();
    const d = currentData;

    let html = "";

    // Header + disclaimer
    html +=
      '<div class="sth-card" style="margin-bottom:20px;">' +
      '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;align-items:flex-start;">' +
      "<div>" +
      '<h2 style="margin:0 0 6px;font-size:1.25rem;color:var(--sth-navy);">Results for “' +
      escapeHtml(d.seed) +
      '”</h2>' +
      '<p style="margin:0;font-size:0.9rem;color:var(--sth-text-muted);">' +
      d.items.length +
      " ideas generated · " +
      new Date(d.generatedAt).toLocaleString() +
      "</p></div>" +
      '<div class="sth-actions-bar" style="margin:0;">' +
      '<button type="button" class="sth-btn sth-btn--outline sth-btn--sm" id="sth-kw-csv">Download CSV</button>' +
      '<button type="button" class="sth-btn sth-btn--ghost sth-btn--sm" id="sth-kw-save">Save list</button>' +
      '<button type="button" class="sth-btn sth-btn--ghost sth-btn--sm" id="sth-kw-copy-all">Copy all</button>' +
      "</div></div>" +
      '<div class="sth-alert sth-alert--info" style="margin-top:16px;margin-bottom:0;">' +
      escapeHtml(d.disclaimer) +
      "</div></div>";

    // Filters
    html +=
      '<div class="sth-card" style="margin-bottom:20px;">' +
      '<div style="display:flex;flex-wrap:wrap;gap:16px;align-items:center;">' +
      '<div><label class="sth-label" style="margin-bottom:4px;">Type</label>' +
      '<select id="sth-filter-type" class="sth-select" style="width:auto;min-width:140px;">' +
      '<option value="all">All types</option>' +
      '<option value="variation">Variations</option>' +
      '<option value="long-tail">Long-tail</option>' +
      '<option value="question">Questions</option>' +
      '<option value="alphabetical">Alphabetical</option>' +
      '<option value="related">Related</option>' +
      "</select></div>" +
      '<div><label class="sth-label" style="margin-bottom:4px;">Intent</label>' +
      '<select id="sth-filter-intent" class="sth-select" style="width:auto;min-width:140px;">' +
      '<option value="all">All intents</option>' +
      '<option value="informational">Informational</option>' +
      '<option value="navigational">Navigational</option>' +
      '<option value="commercial">Commercial</option>' +
      '<option value="transactional">Transactional</option>' +
      "</select></div>" +
      '<div><label class="sth-label" style="margin-bottom:4px;">Sort</label>' +
      '<select id="sth-sort-mode" class="sth-select" style="width:auto;min-width:140px;">' +
      '<option value="alpha">A–Z</option>' +
      '<option value="words">Word count</option>' +
      '<option value="intent">Intent</option>' +
      "</select></div>" +
      '<div style="font-size:0.9rem;color:var(--sth-text-muted);align-self:flex-end;padding-bottom:4px;">' +
      items.length +
      " showing</div></div></div>";

    // Table
    html +=
      '<div class="sth-card" style="margin-bottom:20px;padding:0;overflow:hidden;">' +
      '<div class="sth-table-wrap" style="border:none;border-radius:0;">' +
      '<table class="sth-table"><thead><tr>' +
      "<th>Keyword</th><th>Type</th><th>Intent</th><th>Words</th><th></th>" +
      "</tr></thead><tbody>";

    if (items.length === 0) {
      html +=
        '<tr><td colspan="5" style="text-align:center;color:#94a3b8;padding:24px;">No keywords match the current filters.</td></tr>';
    } else {
      items.forEach(function (item) {
        html +=
          "<tr>" +
          "<td><strong>" +
          escapeHtml(item.keyword) +
          "</strong></td>" +
          "<td>" +
          escapeHtml(item.type) +
          "</td>" +
          "<td><span class=\"sth-badge\">" +
          escapeHtml(item.intent) +
          "</span></td>" +
          "<td>" +
          item.words +
          "</td>" +
          '<td><button type="button" class="sth-btn sth-btn--ghost sth-btn--sm sth-copy-one" data-kw="' +
          escapeAttr(item.keyword) +
          '">Copy</button></td>' +
          "</tr>";
      });
    }
    html += "</tbody></table></div></div>";

    // Clusters summary
    html +=
      '<div class="sth-card" style="margin-bottom:20px;">' +
      '<h3 style="margin:0 0 14px;font-size:1.05rem;color:var(--sth-navy);">Intent clusters</h3>' +
      '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;">';
    Object.keys(d.clusters).forEach(function (intent) {
      const count = d.clusters[intent].length;
      html +=
        '<div style="background:#f8fafc;border-radius:12px;padding:14px;text-align:center;">' +
        '<div style="font-size:1.4rem;font-weight:800;color:var(--sth-navy);">' +
        count +
        "</div>" +
        '<div style="font-size:0.8rem;font-weight:600;color:#64748b;text-transform:capitalize;">' +
        intent +
        "</div></div>";
    });
    html += "</div></div>";

    // Blog titles
    html += sectionList("Blog title suggestions", d.blogTitles);
    html += sectionList("FAQ question suggestions", d.faqQuestions);
    html += sectionList("Content topic ideas", d.topics);

    container.innerHTML = html;
    container.hidden = false;
    container.scrollIntoView({ behavior: "smooth", block: "start" });

    // Restore filter values
    const ft = document.getElementById("sth-filter-type");
    const fi = document.getElementById("sth-filter-intent");
    const sm = document.getElementById("sth-sort-mode");
    if (ft) ft.value = activeFilter;
    if (fi) fi.value = activeIntent;
    if (sm) sm.value = sortMode;

    // Wire events
    if (ft) {
      ft.addEventListener("change", function () {
        activeFilter = ft.value;
        renderResults();
      });
    }
    if (fi) {
      fi.addEventListener("change", function () {
        activeIntent = fi.value;
        renderResults();
      });
    }
    if (sm) {
      sm.addEventListener("change", function () {
        sortMode = sm.value;
        renderResults();
      });
    }

    document.querySelectorAll(".sth-copy-one").forEach(function (btn) {
      btn.addEventListener("click", function () {
        copyText(btn.getAttribute("data-kw"));
        btn.textContent = "Copied";
        setTimeout(function () {
          btn.textContent = "Copy";
        }, 1200);
      });
    });

    const csvBtn = document.getElementById("sth-kw-csv");
    if (csvBtn) csvBtn.addEventListener("click", exportCsv);

    const copyAllBtn = document.getElementById("sth-kw-copy-all");
    if (copyAllBtn) {
      copyAllBtn.addEventListener("click", function () {
        const text = getFilteredItems()
          .map(function (i) {
            return i.keyword;
          })
          .join("\n");
        copyText(text);
        copyAllBtn.textContent = "Copied!";
        setTimeout(function () {
          copyAllBtn.textContent = "Copy all";
        }, 1200);
      });
    }

    const saveBtn = document.getElementById("sth-kw-save");
    if (saveBtn) saveBtn.addEventListener("click", saveList);
  }

  function sectionList(title, arr) {
    let html =
      '<div class="sth-card" style="margin-bottom:20px;">' +
      '<h3 style="margin:0 0 12px;font-size:1.05rem;color:var(--sth-navy);">' +
      escapeHtml(title) +
      '</h3><ul style="margin:0;padding-left:18px;font-size:0.95rem;color:#334155;">';
    arr.forEach(function (item) {
      html +=
        '<li style="margin-bottom:6px;display:flex;justify-content:space-between;gap:12px;align-items:center;">' +
        "<span>" +
        escapeHtml(item) +
        '</span> <button type="button" class="sth-btn sth-btn--ghost sth-btn--sm sth-copy-one" data-kw="' +
        escapeAttr(item) +
        '">Copy</button></li>';
    });
    html += "</ul></div>";
    return html;
  }

  function escapeHtml(str) {
    if (!str) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function escapeAttr(str) {
    return escapeHtml(str).replace(/'/g, "&#39;");
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).catch(function () {
        fallbackCopy(text);
      });
    } else {
      fallbackCopy(text);
    }
  }

  function fallbackCopy(text) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand("copy");
    } catch (e) {}
    document.body.removeChild(ta);
  }

  function exportCsv() {
    if (!currentData) return;
    const items = getFilteredItems();
    const rows = [["Keyword", "Type", "Intent", "Word Count"]];
    items.forEach(function (i) {
      rows.push([i.keyword, i.type, i.intent, i.words]);
    });
    rows.push([]);
    rows.push(["Blog Titles"]);
    currentData.blogTitles.forEach(function (t) {
      rows.push([t]);
    });
    rows.push([]);
    rows.push(["FAQ Questions"]);
    currentData.faqQuestions.forEach(function (t) {
      rows.push([t]);
    });

    const csv = rows
      .map(function (row) {
        return row
          .map(function (c) {
            return '"' + String(c == null ? "" : c).replace(/"/g, '""') + '"';
          })
          .join(",");
      })
      .join("\n");

    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download =
      "keywords-" +
      currentData.seed.replace(/\s+/g, "-").slice(0, 30) +
      "-" +
      new Date().toISOString().slice(0, 10) +
      ".csv";
    a.click();
    URL.revokeObjectURL(a.href);
  }

  function saveList() {
    if (!currentData) return;
    try {
      const key = "sth_kw_lists";
      const existing = JSON.parse(localStorage.getItem(key) || "[]");
      existing.unshift({
        seed: currentData.seed,
        savedAt: new Date().toISOString(),
        count: currentData.items.length,
        items: currentData.items.map(function (i) {
          return i.keyword;
        })
      });
      // Keep last 20
      localStorage.setItem(key, JSON.stringify(existing.slice(0, 20)));
      const btn = document.getElementById("sth-kw-save");
      if (btn) {
        btn.textContent = "Saved!";
        setTimeout(function () {
          btn.textContent = "Save list";
        }, 1500);
      }
      renderSavedLists();
    } catch (e) {
      alert("Could not save to browser storage.");
    }
  }

  function renderSavedLists() {
    const el = document.getElementById("sth-saved-lists");
    if (!el) return;
    try {
      const lists = JSON.parse(localStorage.getItem("sth_kw_lists") || "[]");
      if (!lists.length) {
        el.innerHTML =
          '<p style="color:#94a3b8;font-size:0.9rem;margin:0;">No saved lists yet.</p>';
        return;
      }
      let html = '<ul style="margin:0;padding:0;list-style:none;">';
      lists.forEach(function (list, idx) {
        html +=
          '<li style="display:flex;justify-content:space-between;gap:12px;align-items:center;padding:10px 0;border-bottom:1px solid #e2e8f0;">' +
          "<div><strong>" +
          escapeHtml(list.seed) +
          '</strong> <span style="font-size:0.8rem;color:#94a3b8;">(' +
          list.count +
          " keywords · " +
          new Date(list.savedAt).toLocaleDateString() +
          ")</span></div>" +
          '<div style="display:flex;gap:6px;">' +
          '<button type="button" class="sth-btn sth-btn--ghost sth-btn--sm sth-load-list" data-idx="' +
          idx +
          '">Load</button>' +
          '<button type="button" class="sth-btn sth-btn--ghost sth-btn--sm sth-delete-list" data-idx="' +
          idx +
          '">Delete</button>' +
          "</div></li>";
      });
      html += "</ul>";
      el.innerHTML = html;

      el.querySelectorAll(".sth-load-list").forEach(function (btn) {
        btn.addEventListener("click", function () {
          const idx = parseInt(btn.getAttribute("data-idx"), 10);
          const list = lists[idx];
          if (!list) return;
          // Re-generate from seed so full structure is available
          document.getElementById("sth-kw-seed").value = list.seed;
          runGenerate();
        });
      });
      el.querySelectorAll(".sth-delete-list").forEach(function (btn) {
        btn.addEventListener("click", function () {
          const idx = parseInt(btn.getAttribute("data-idx"), 10);
          lists.splice(idx, 1);
          localStorage.setItem("sth_kw_lists", JSON.stringify(lists));
          renderSavedLists();
        });
      });
    } catch (e) {
      el.innerHTML = "";
    }
  }

  function runGenerate() {
    const seedInput = document.getElementById("sth-kw-seed");
    const seed = seedInput ? seedInput.value.trim() : "";
    const langSel = document.getElementById("sth-kw-lang");
    const countrySel = document.getElementById("sth-kw-country");
    const errBox = document.getElementById("sth-kw-error");

    if (errBox) {
      errBox.hidden = true;
      errBox.textContent = "";
    }

    const result = generateFromSeed(seed, {
      language: langSel ? langSel.value : "en",
      country: countrySel ? countrySel.value : "us"
    });

    if (result.error) {
      if (errBox) {
        errBox.hidden = false;
        errBox.textContent = result.error;
      }
      return;
    }

    currentData = result;
    activeFilter = "all";
    activeIntent = "all";
    sortMode = "alpha";
    renderResults();
  }

  function init() {
    const runBtn = document.getElementById("sth-kw-run");
    if (runBtn) runBtn.addEventListener("click", runGenerate);

    const seedInput = document.getElementById("sth-kw-seed");
    if (seedInput) {
      seedInput.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
          e.preventDefault();
          runGenerate();
        }
      });
    }

    renderSavedLists();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

  // Expose for testing
  STH.KeywordResearch.generateFromSeed = generateFromSeed;
})();
