# -*- coding: utf-8 -*-
"""頁面產生器：把共用的 header/footer 與各頁的雙語內容組成純靜態 HTML。

產出的是純 HTML/CSS，網站本身不需要任何建置步驟；這支腳本只是為了讓
導覽列、頁尾、信箱這類重複區塊改一次就好。改完執行：

    python3 tools/build_pages.py

中英文兩種版本都寫進同一份 HTML，靠 CSS（:root[data-lang]）顯示其中一種。
"""
import os, io, hashlib

SITE = "https://hungyi-tw.net"
UPDATED = "2026.11.30"
MAIL_DISPLAY = "ian933024 [at] gmail.com"
MAIL_HREF = "mailto:ian933024@gmail.com"
GITHUB = "https://github.com/ian933024"

# TODO: 以下兩位老師的英文拼法資料裡沒有，是用通行拼法填的，請確認後修改。
ADVISOR_KO_EN = "Li-Wei Ko"        # 柯立偉
ADVISOR_CHUANG_EN = "Chun-Hsiang Chuang"  # 莊鈞翔

NAV = [
    ("/research/",     "RESEARCH",     "research"),
    ("/publications/", "PUBLICATIONS", "publications"),
    ("/teaching/",     "TEACHING",     "teaching"),
    ("/dev/",          "DEV",          "dev"),
]

def asset(path):
    """把 /assets/... 加上內容雜湊當版本號。

    _headers 給 /assets/* 五分鐘快取，所以檔名（含查詢字串）必須隨內容改變，
    否則回訪者會有幾分鐘是新 HTML 配舊的 CSS/JS。雜湊由檔案內容算出，改了就會自動換，
    不會有忘記手動 bump 版本的問題。"""
    local = os.path.join("public", path.lstrip("/"))
    with open(local, "rb") as f:
        h = hashlib.md5(f.read()).hexdigest()[:8]
    return path + "?v=" + h


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Newsreader:opsz,wght@6..72,400;6..72,500'
         '&amp;family=Noto+Serif+TC:wght@400;500'
         '&amp;family=IBM+Plex+Sans:wght@400;500;600'
         '&amp;family=IBM+Plex+Sans+TC:wght@400;500;600'
         '&amp;family=IBM+Plex+Mono:wght@400&amp;display=swap">')

BOOT = """<script>
    /* 在畫面繪製前套用語言與主題，避免切換時閃一下 */
    (function () {
      var r = document.documentElement;
      r.classList.remove('no-js');
      try {
        var l = localStorage.getItem('lang');
        if (l !== 'zh' && l !== 'en') l = /^zh/i.test(navigator.language || '') ? 'zh' : 'en';
        r.setAttribute('data-lang', l);
        r.setAttribute('lang', l === 'en' ? 'en' : 'zh-Hant-TW');
        var t = localStorage.getItem('theme');
        if (t === 'light' || t === 'dark') r.setAttribute('data-theme', t);
      } catch (e) {}
      setTimeout(function () { r.classList.add('reveal-fallback'); }, 2000);
    })();
  </script>"""


# --------------------------------------------------------------------------
# 雙語小工具
# --------------------------------------------------------------------------
def t(zh, en):
    """行內雙語片段。"""
    return '<span class="i18n-zh">' + zh + '</span><span class="i18n-en">' + en + '</span>'


def tb(tag, cls, zh, en):
    """區塊級雙語元素（整個元素換掉）。"""
    return ('<' + tag + ' class="' + cls + ' i18n-zh">' + zh + '</' + tag + '>'
            '<' + tag + ' class="' + cls + ' i18n-en">' + en + '</' + tag + '>')


def prose(pairs):
    """一組段落，每筆是 (中文, English)。"""
    zh = "".join('<p>' + a + '</p>' for a, b in pairs)
    en = "".join('<p>' + b + '</p>' for a, b in pairs)
    return ('        <div class="prose body i18n-zh">' + zh + '</div>\n'
            '        <div class="prose body i18n-en">' + en + '</div>')


# --------------------------------------------------------------------------
# 版面骨架
# --------------------------------------------------------------------------
def head(title_zh, title_en, desc_zh, desc_en, canonical, noindex=False):
    robots = '\n  <meta name="robots" content="noindex, nofollow">' if noindex else ''
    return ('<!DOCTYPE html>\n'
            '<html lang="zh-Hant-TW" data-lang="zh" class="no-js"\n'
            '      data-title-zh="' + title_zh + '" data-title-en="' + title_en + '"\n'
            '      data-desc-zh="' + desc_zh + '" data-desc-en="' + desc_en + '">\n'
            '<head>\n'
            '  <meta charset="utf-8">\n'
            '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '  <title>' + title_zh + '</title>\n'
            '  <meta name="description" content="' + desc_zh + '">' + robots + '\n'
            '  <link rel="canonical" href="' + SITE + canonical + '">\n'
            '  <meta property="og:type" content="website">\n'
            '  <meta property="og:title" content="' + title_zh + '">\n'
            '  <meta property="og:description" content="' + desc_zh + '">\n'
            '  <meta property="og:url" content="' + SITE + canonical + '">\n'
            '  <meta property="og:locale" content="zh_TW">\n'
            '  <meta property="og:locale:alternate" content="en_US">\n'
            '  <meta name="theme-color" content="#faf8f4" media="(prefers-color-scheme: light)">\n'
            '  <meta name="theme-color" content="#151412" media="(prefers-color-scheme: dark)">\n'
            '  <link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
            '  ' + FONTS + '\n'
            '  <link rel="stylesheet" href="' + asset('/assets/css/tokens.css') + '">\n'
            '  <link rel="stylesheet" href="' + asset('/assets/css/site.css') + '">\n'
            '  ' + BOOT + '\n'
            '</head>\n'
            '<body>\n'
            '  <a class="skip-link body-sm" href="#main">' + t('跳到主要內容', 'Skip to content') + '</a>\n')


def header(active):
    CUR = ' aria-current="page"'
    nav = "\n".join(
        '          <a href="%s"%s>%s</a>' % (href, CUR if key == active else "", label)
        for href, label, key in NAV
    )
    return ('  <header class="site-header">\n'
            '    <div class="wrap wrap--wide">\n'
            '      <div class="site-header__bar">\n'
            '        <a class="site-header__mark" href="/">' + t('余竑毅', 'Hung-Yi Yu') + '</a>\n'
            '        <nav class="site-nav label" aria-label="Main">\n'
            + nav + '\n'
            '        </nav>\n'
            '        <div class="site-header__aside label">\n'
            '          <a href="' + GITHUB + '" rel="me noopener" target="_blank">GITHUB</a>\n'
            '          <button class="lang-toggle" type="button" data-lang-toggle data-lang-label="en">EN</button>\n'
            '          <button class="theme-toggle" type="button" data-theme-toggle>DARK</button>\n'
            '        </div>\n'
            '      </div>\n'
            '    </div>\n'
            '  </header>\n\n'
            '  <main id="main">\n')


FOOTER = ('  </main>\n\n'
          '  <footer class="site-footer">\n'
          '    <div class="wrap wrap--wide site-footer__inner">\n'
          '      <div class="site-footer__cols">\n'
          '        <div>\n'
          '          <p class="site-footer__label label">CONTACT</p>\n'
          '          <a class="site-footer__mail" href="' + MAIL_HREF + '">' + MAIL_DISPLAY + '</a>\n'
          '        </div>\n'
          '        <nav class="site-footer__links label" aria-label="Links">\n'
          '          <a href="' + GITHUB + '" rel="me noopener" target="_blank">GITHUB</a>\n'
          '        </nav>\n'
          '      </div>\n'
          '      <div class="site-footer__bottom caption">\n'
          '        <span>' + t('新竹 · 台灣', 'Hsinchu, Taiwan') + '</span>\n'
          '        <span class="mono-sm">' + t('最後更新 ', 'Updated ') + UPDATED + '</span>\n'
          '      </div>\n'
          '    </div>\n'
          '  </footer>\n\n'
          '  <script src="' + asset('/assets/js/site.js') + '" defer></script>\n'
          '</body>\n'
          '</html>\n')


def section(kicker, title_zh, title_en, body, more=None, more_zh=None, more_en=None):
    more_html = ''
    if more:
        more_html = ('\n        <a class="section__more body-sm" href="' + more + '">'
                     + t(more_zh + ' →', more_en + ' →') + '</a>')
    return ('    <section class="section wrap wrap--wide reveal">\n'
            '      <p class="section__kicker label">' + kicker + '</p>\n'
            '      <div class="section__row">\n'
            '        ' + tb('h2', 'section__title h1', title_zh, title_en) + more_html + '\n'
            '      </div>\n'
            '      <div class="section__body">\n'
            + body + '\n'
            '      </div>\n'
            '    </section>\n')


def page_head_block(kicker, title_zh, title_en, intro_zh, intro_en):
    return ('    <div class="wrap wrap--wide page-head">\n'
            '      <p class="page-head__kicker label">' + kicker + '</p>\n'
            '      ' + tb('h1', 'page-head__title display-l', title_zh, title_en) + '\n'
            '      ' + tb('p', 'page-head__intro body', intro_zh, intro_en) + '\n'
            '    </div>\n')


def card(title_zh, title_en, href, status_zh, status_en, desc_zh, desc_en, stats):
    """stats: [(中文, English), ...]"""
    status = ''
    if status_zh:
        status = '<span class="tag tag--accent">' + t(status_zh, status_en) + '</span>'
    link_open = '<a href="' + href + '">' if href else '<span>'
    link_close = '</a>' if href else '</span>'
    stat_html = "".join('<span>' + t(a, b) + '</span>' for a, b in stats)
    return ('        <article class="card">\n'
            '          <div class="card__top">\n'
            '            <h3 class="card__title h2">' + link_open + t(title_zh, title_en) + link_close + '</h3>\n'
            '            ' + status + '\n'
            '          </div>\n'
            '          <p class="card__desc body-sm">' + t(desc_zh, desc_en) + '</p>\n'
            '          <p class="card__stats mono-sm">' + stat_html + '</p>\n'
            '        </article>')


def cards(items):
    return '        <div class="card-grid">\n' + "\n".join(card(*i) for i in items) + "\n        </div>"


def pub(year, title, authors_html, venue_zh, venue_en, note_zh, note_en):
    note = ''
    if note_zh:
        note = '<span>·</span><span>' + t(note_zh, note_en) + '</span>'
    return ('          <li class="pub-list__item">\n'
            '            <span class="pub-list__year mono-sm">' + year + '</span>\n'
            '            <div>\n'
            '              <p class="pub-list__title h3">' + title + '</p>\n'
            '              <p class="pub-list__authors body-sm">' + authors_html + '</p>\n'
            '              <p class="pub-list__venue caption"><em>' + t(venue_zh, venue_en) + '</em>' + note + '</p>\n'
            '            </div>\n'
            '          </li>')


def pubs(items):
    return '        <ol class="pub-list">\n' + "\n".join(pub(*i) for i in items) + "\n        </ol>"


def entry(when, title_zh, title_en, where_zh, where_en, desc_zh, desc_en):
    desc = ''
    if desc_zh:
        desc = '\n              <p class="entry-list__desc body-sm">' + t(desc_zh, desc_en) + '</p>'
    return ('          <li class="entry-list__item">\n'
            '            <span class="entry-list__when mono-sm">' + when + '</span>\n'
            '            <div>\n'
            '              <h3 class="entry-list__title h3">' + t(title_zh, title_en) + '</h3>\n'
            '              <p class="entry-list__where caption">' + t(where_zh, where_en) + '</p>' + desc + '\n'
            '            </div>\n'
            '          </li>')


def entries(items):
    return '        <ul class="entry-list">\n' + "\n".join(entry(*i) for i in items) + "\n        </ul>"


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", path)


# ==========================================================================
# 共用資料
# ==========================================================================
PROJECT_EEG = (
    "腦波雜訊特徵萃取方法之開發", "EEG Artifact Feature Extraction",
    "", "進行中", "Ongoing",
    "與工研院及鯨揚公司的產學合作計畫。蒐集各類腦波雜訊資料，並把它建成可參數化調整的雜訊模型，讓後續的去雜訊演算法有可控的測試素材。",
    "An industry project with ITRI and a partner company. We collect EEG artifact data and turn it into parameterised noise models, so that denoising algorithms have controllable material to be tested against.",
    [("陽明交大 神經工程實驗室", "NYCU Neural Engineering Lab"),
     ("指導 柯立偉", "Advisor " + ADVISOR_KO_EN),
     ("2026–", "2026–")],
)

PROJECT_PROMPT = (
    "使用編序教學法進行提示工程研究", "Programmed Instruction as Prompt Engineering",
    "", "已結案", "Completed",
    "國科會大專學生研究計畫。把編序教學法拆解步驟、逐步提示的邏輯套用到大型語言模型的提示設計，研究結果投稿至清華大學教育創新研討會。",
    "An NSTC Undergraduate Research Grant. I applied the step-wise logic of programmed instruction to prompt design for large language models; the results were submitted to the NTHU Conference on Educational Innovation.",
    [("國科會大專生計畫", "NSTC Grant"),
     ("指導 莊鈞翔", "Advisor " + ADVISOR_CHUANG_EN),
     ("2024–2025", "2024–2025")],
)

PUB_P300 = (
    "2026",
    "Task-Invariant P300 Responses in Athletes During Mathematical Tasks",
    "Chia-Chi Hsu, <strong>Hung-Yi Yu</strong>, Hui-Yu Hsu, Tsu-Jen Ding, Chen-Yu Yao, &amp; Zai-Fu Yao",
    "Psychonomic Society 2026 Annual Meeting", "Psychonomic Society 2026 Annual Meeting",
    "海報發表（已接受）", "Poster, accepted",
)

# ==========================================================================
# 首頁
# ==========================================================================
home = head(
    "余竑毅 — 腦科技與教育",
    "Hung-Yi Yu — Brain Technology and Education",
    "陽明交通大學腦科技碩士生。腦波訊號的雜訊處理，以及四年的教育現場經驗。",
    "Master&#39;s student in brain technology at NYCU. EEG noise characterisation, and four years of hands-on teaching.",
    "/",
) + header(None) + (
    '    <div class="wrap wrap--wide hero">\n'
    '      ' + tb('h1', 'hero__name display-xl', '余竑毅', 'Hung-Yi Yu') + '\n'
    '      ' + tb('p', 'hero__lead lead',
                 '我在陽明交通大學讀腦科技，研究腦波訊號裡的雜訊該怎麼描述與分離。在那之前我念教育，也在教學現場待了四年——對我來說這是同一個問題的兩端。',
                 'I study brain technology at NYCU, working on how to describe and separate noise in EEG signals. Before that I studied education and spent four years teaching. To me these are two ends of the same question.') + '\n'
    '      <p class="hero__meta caption">\n'
    '        <span class="hero__dot" aria-hidden="true"></span>\n'
    '        <span>' + t('碩士生 · 國立陽明交通大學 腦科技跨領域工程碩士學位學程 · 新竹',
                        'MSc student · Interdisciplinary Program of Brain Technology Engineering, NYCU · Hsinchu, Taiwan') + '</span>\n'
    '      </p>\n'
    '      <p class="hero__actions">\n'
    '        <a class="btn btn--primary" href="' + MAIL_HREF + '">' + t('寄信給我', 'Email me') + '</a>\n'
    '      </p>\n'
    '    </div>\n\n'
) + section(
    "ABOUT", "關於", "About",
    prose([
        ("我在清華大學念教育與學習科技，2026 年畢業後進入陽明交通大學電機學院的腦科技跨領域工程碩士學位學程，指導教授是柯立偉老師。目前在神經工程實驗室參與一個與工研院、鯨揚公司的產學合作計畫，負責蒐集腦波雜訊資料，並把它做成可參數化調整的雜訊訊號。",
         "I studied Education and Learning Sciences at National Tsing Hua University, and since 2026 I have been in the Interdisciplinary Program of Brain Technology Engineering at National Yang Ming Chiao Tung University, advised by Prof. " + ADVISOR_KO_EN + ". In the Neural Engineering Lab I work on an industry project with ITRI and a partner company, collecting EEG artifact data and turning it into parameterised noise signals."),
        ("在那之前，我在清大許慧玉老師的實驗室當研究助理，每週固定到台大醫院新竹分院進行腦波收案，對象是阿茲海默症與帕金森氏症的長者，同時也負責訓練其他收案人員。大學期間拿過國科會大專學生研究計畫，題目是把編序教學法的概念用在大型語言模型的提示工程上。",
         "Before that I was a research assistant in Prof. Hui-Yu Hsu&#39;s lab at NTHU, travelling weekly to NTUH Hsinchu Branch to collect EEG data from older adults with Alzheimer&#39;s and Parkinson&#39;s disease, and training other data collectors. As an undergraduate I held an NSTC Undergraduate Research Grant applying programmed-instruction principles to prompt engineering for large language models."),
        ("教學方面，我在清大教育服務團辦過與參與過二十場以上營隊，長期在尖石國中與東園國小做課輔，也帶過國中與國小的家教。另外有兩次赴日本的教育見習，2025 年那次擔任總召。",
         "On the teaching side, I ran or took part in more than twenty camps with the NTHU Education Service Corps, tutored long-term at Jianshi Junior High and Dongyuan Elementary School, and taught private students at both levels. I have also joined two education practicum trips to Japan, serving as coordinator for the 2025 one."),
    ]) + '\n'
    '        <p class="tag-row" style="margin-top: var(--space-6)">\n'
    '          <span class="tag">' + t('英語 CEFR B2', 'English CEFR B2') + '</span>'
    '<span class="tag">' + t('日語 JLPT N3', 'Japanese JLPT N3') + '</span>'
    '<span class="tag tag--highlight">' + t('國科會大專生計畫', 'NSTC Research Grant') + '</span>\n'
    '        </p>',
) + section(
    "RESEARCH", "研究計畫", "Research Projects",
    cards([PROJECT_EEG, PROJECT_PROMPT]),
    more="/research/", more_zh="研究全部", more_en="All research",
) + section(
    "PUBLICATIONS", "學術發表", "Presentations",
    pubs([PUB_P300]),
    more="/publications/", more_zh="全部發表", more_en="All presentations",
) + section(
    "TEACHING", "教學經驗", "Teaching",
    entries([
        ("2025–2026", "研究助理", "Research Assistant",
         "國立清華大學 許慧玉教授實驗室 · 台大醫院新竹分院",
         "Prof. Hui-Yu Hsu&#39;s Lab, NTHU · NTUH Hsinchu Branch",
         "負責腦波研究的收案與現場操作，熟悉無線乾式電極腦波帽，並對其他收案人員進行教學。",
         "Ran EEG data collection sessions, worked hands-on with wireless dry-electrode headsets, and trained other data collectors."),
        ("2023–2024", "教育服務團 幹部", "Education Service Corps, Officer",
         "國立清華大學", "National Tsing Hua University",
         "舉辦及參加超過二十場營隊。", "Organised and joined more than twenty camps."),
    ]),
    more="/teaching/", more_zh="全部教學經驗", more_en="All teaching",
) + FOOTER

write("public/index.html", home)

# ==========================================================================
# Research
# ==========================================================================
research = head(
    "研究 — 余竑毅", "Research — Hung-Yi Yu",
    "腦波雜訊特徵萃取、提示工程研究，以及臨床腦波收案經驗。",
    "EEG artifact feature extraction, prompt engineering research, and clinical EEG data collection.",
    "/research/",
) + header("research") + page_head_block(
    "RESEARCH", "研究", "Research",
    "我的研究圍繞腦波訊號本身：怎麼量得準、怎麼把雜訊和訊號分開，以及量到的東西能不能說明認知歷程的個別差異。",
    "My work centres on the EEG signal itself: how to measure it reliably, how to separate noise from signal, and whether what we measure can speak to individual differences in cognition.",
) + section(
    "PROJECTS", "研究計畫", "Projects",
    cards([PROJECT_EEG, PROJECT_PROMPT]),
) + section(
    "EXPERIENCE", "研究經歷", "Research Experience",
    entries([
        ("2025.06–2026.06", "研究助理", "Research Assistant",
         "國立清華大學 許慧玉教授實驗室 · 指導：許慧玉教授、姚在府教授",
         "Prof. Hui-Yu Hsu&#39;s Lab, NTHU · Advisors: Hui-Yu Hsu, Zai-Fu Yao",
         "每週固定前往台大醫院新竹分院進行腦波研究收案，對象為阿茲海默症或帕金森氏症之長者。熟悉無線乾式電極腦波帽的操作，並負責對其他收案人員進行教學。",
         "Travelled weekly to NTUH Hsinchu Branch to collect EEG data from older adults with Alzheimer&#39;s or Parkinson&#39;s disease. Experienced with wireless dry-electrode EEG headsets, and responsible for training other data collectors."),
    ]),
) + section(
    "TRAINING", "訓練與獎項", "Training and Awards",
    entries([
        ("2025.08", "MRI 安全講習", "MRI Safety Training",
         "國立成功大學", "National Cheng Kung University",
         "通過 MRI 安全講習考試並取得證書，具操作 MRI 實驗電腦資格。",
         "Passed the MRI safety certification exam; qualified to operate MRI experiment workstations."),
        ("2023.12", "教育大數據分析競賽", "Educational Big Data Analytics Competition",
         "教育部 · 全國賽入圍", "Ministry of Education · National finalist",
         "", ""),
    ]),
) + section(
    "METHODS", "方法與工具", "Methods and Tools",
    prose([
        ("訊號處理以 MATLAB 的 EEGLAB 與 ERPLAB 為主，分析與視覺化則在 MATLAB 與 Python 之間來回。相較於把個別差異當成需要平均掉的雜訊，我比較傾向把它當成訊號本身。",
         "Signal processing is mostly done in MATLAB with EEGLAB and ERPLAB; analysis and visualisation move between MATLAB and Python. Rather than treating individual differences as noise to be averaged away, I tend to treat them as the signal."),
        ("硬體上熟悉無線乾式電極腦波帽在非實驗室環境的操作——醫院診間、教室這類地方的訊號品質問題，是我研究雜訊的起點。",
         "On the hardware side, I am used to running wireless dry-electrode EEG headsets outside the lab. The signal-quality problems of clinics and classrooms are where my interest in artifacts began."),
    ]),
) + FOOTER

write("public/research/index.html", research)

# ==========================================================================
# Publications
# ==========================================================================
publications = head(
    "學術發表 — 余竑毅", "Presentations — Hung-Yi Yu",
    "研討會發表與學術產出。",
    "Conference presentations and academic output.",
    "/publications/",
) + header("publications") + page_head_block(
    "PUBLICATIONS", "學術發表", "Presentations",
    "依年份由新到舊排列。目前以研討會發表為主，期刊論文還在路上。",
    "Listed newest first. Conference work for now; journal articles are still on the way.",
) + section(
    "CONFERENCE", "研討會發表", "Conference Presentations",
    pubs([PUB_P300]),
) + FOOTER

write("public/publications/index.html", publications)

# ==========================================================================
# Teaching
# ==========================================================================
teaching = head(
    "教學 — 余竑毅", "Teaching — Hung-Yi Yu",
    "課輔、家教、營隊與海外教育見習經驗。",
    "Tutoring, camps, and education practicum experience in Taiwan and Japan.",
    "/teaching/",
) + header("teaching") + page_head_block(
    "TEACHING", "教學", "Teaching",
    "我的教學經驗大多不在標準的課堂裡：資源班、住宿生課輔、一對一家教。這些場景的共同點是進度表沒有用，得先知道學生卡在哪一步。",
    "Most of my teaching has happened outside standard classrooms: resource rooms, dormitory tutoring, one-on-one sessions. What they have in common is that a syllabus does not help; you first have to find the exact step where the student is stuck.",
) + section(
    "TUTORING", "教學與課輔", "Tutoring",
    entries([
        ("2023.09–2026.06", "家教 · 國中全科", "Private Tutor · Junior High, All Subjects",
         "一對一", "One-on-one",
         "為一位有特殊學習需求的國中生進行三年的全科教學，會考成績從 4C 提升至 2B2C（英文除外）。",
         "Three years of all-subject tutoring for a junior-high student with specific learning needs; entrance-exam results improved from 4C to 2B2C (excluding English)."),
        ("2025.03–2026.02", "家教 · 國小作文", "Private Tutor · Elementary Writing",
         "三位高年級學生", "Three upper-grade students",
         "為三位國小高年級學生設計並帶領作文課程，持續一年。",
         "Designed and taught a year-long writing course for three upper-grade elementary students."),
        ("2025.02–2025.06", "住宿生課輔教師", "Dormitory Tutor",
         "新竹縣尖石國中", "Jianshi Junior High School, Hsinchu County", "", ""),
        ("2022.09–2024.06", "資源班課輔教師", "Resource Room Tutor",
         "新竹市東園國小", "Dongyuan Elementary School, Hsinchu City", "", ""),
    ]),
) + section(
    "OUTREACH", "教育服務與海外見習", "Outreach and Practicum",
    entries([
        ("2023–2024", "教育服務團 幹部", "Education Service Corps, Officer",
         "國立清華大學 · 社團", "National Tsing Hua University · Student organisation",
         "舉辦及參加超過二十場營隊，負責課程設計與現場執行。",
         "Organised and joined more than twenty camps, responsible for curriculum design and on-site delivery."),
        ("2025.06", "日本大阪中華學校教育見習", "Education Practicum, Osaka Chinese School",
         "國立清華大學師資培育中心 · 總召",
         "NTHU Center for Teacher Education · Coordinator",
         "為期兩週的見習，規劃四堂以上入班文化交流課程，並在團隊中擔任總召，統籌公共事務。",
         "A two-week practicum. I designed more than four in-class cultural exchange lessons and served as team coordinator."),
        ("2024.06", "光罩日本教育見習計劃", "Japan Education Practicum Program",
         "國立清華大學／光照基金會 · 見習成員",
         "NTHU / Photomask Foundation · Participant",
         "前往日本愛媛，參訪當地幼兒園、國小、國中及高中，於幼兒園與國中進行試教，並以教師訪談進行跨國教育行動研究。",
         "Visited kindergartens through high schools in Ehime, Japan; taught trial lessons at a kindergarten and a junior high, and conducted cross-national action research through teacher interviews."),
    ]),
) + section(
    "APPROACH", "教學理念", "Approach",
    prose([
        ("先動手，再講理論。課輔和家教教會我的是：學生說「我不懂」的時候，通常不知道自己是在哪一步不懂——找到那一步比重講一次有用得多。",
         "Hands first, theory second. What tutoring taught me is that when a student says &ldquo;I don&#39;t get it&rdquo;, they usually cannot say which step lost them. Finding that step is far more useful than explaining the whole thing again."),
        ("這也是我後來對腦波感興趣的原因。如果能在學生說得出口之前，就看見理解有沒有發生，教學的回饋迴路會短很多。",
         "That is also why I became interested in EEG. If we could see whether comprehension is happening before a student can put it into words, the feedback loop of teaching would get a great deal shorter."),
    ]),
) + FOOTER

write("public/teaching/index.html", teaching)

# ==========================================================================
# Dev
# ==========================================================================
dev = head(
    "開發 — 余竑毅", "Builds — Hung-Yi Yu",
    "自己寫來解決研究與教學問題的工具與網站。",
    "Tools and sites built to solve my own research and teaching problems.",
    "/dev/",
) + header("dev") + page_head_block(
    "DEV", "開發", "Builds",
    "為了解決自己研究或教學上的麻煩而寫的東西。做得起來的就留著用。",
    "Things I built to solve problems in my own research and teaching. The ones that worked, I kept using.",
) + section(
    "PROJECTS", "專案", "Projects",
    cards([
        ("foliowl", "foliowl",
         "https://foliowl.hungyi-tw.net", "維護中", "Maintained",
         "版本化的個人經歷庫與學術履歷產生器。每一筆經歷存成可版本控制的條目，再依不同用途組合成履歷。這個網站的內容就是從它匯出的。",
         "A versioned personal experience archive and academic CV builder. Every entry is stored as a version-controlled record, then assembled into CVs for different purposes. The content of this site was exported from it.",
         [("Cloudflare Workers", "Cloudflare Workers"),
          ("foliowl.hungyi-tw.net", "foliowl.hungyi-tw.net"),
          ("2026–", "2026–")]),
        ("這個網站", "This site",
         "https://github.com/ian933024/hungyi-tw", "", "",
         "純 HTML 與 CSS，沒有框架也沒有建置步驟，部署在 Cloudflare Pages。所有顏色、字級與間距都來自一套自己寫的 design system。",
         "Plain HTML and CSS, no framework and no build step, deployed on Cloudflare Pages. Every colour, type size and spacing step comes from a design system I wrote for it.",
         [("HTML / CSS", "HTML / CSS"),
          ("Cloudflare Pages", "Cloudflare Pages"),
          ("2026", "2026")]),
    ]),
) + section(
    "WHY", "寫在這裡的原因", "Why These Are Here",
    prose([
        ("學術網站通常只放論文，但研究過程中真正花掉最多時間的，往往是那些沒有人會引用的工具。把它們寫出來，一方面是給未來的自己備忘，一方面是如果有人遇到同樣的問題，可以少走一段。",
         "Academic sites usually list only papers, but the things that eat the most time in research are often the tools nobody will ever cite. Writing them down is partly a note to my future self, and partly so that anyone hitting the same problem has a shorter path."),
    ]),
) + FOOTER

write("public/dev/index.html", dev)

# ==========================================================================
# Notes（結構先備好，尚未開放）
# ==========================================================================
notes = head(
    "筆記 — 余竑毅", "Notes — Hung-Yi Yu",
    "研究與教學過程中的筆記。", "Notes from research and teaching.",
    "/notes/", noindex=True,
) + header(None) + page_head_block(
    "NOTES", "筆記", "Notes",
    "這一頁還沒開放。結構與樣式都已經備好，要開始寫的時候把下面註解掉的列表打開、並在導覽列加上一行即可。",
    "This page is not open yet. The structure and styles are ready; uncomment the list below and add a nav entry when you want to start writing.",
) + ('    <section class="section wrap wrap--wide reveal">\n'
    '      <div class="section__body">\n'
    + prose([("目前沒有公開的文章。", "No public posts yet.")]) + '\n'
    '''
        <!-- 開站步驟：
             1. tools/build_pages.py 的 NAV 陣列加入 ("/notes/", "NOTES", "notes")
             2. 移除本頁 head() 呼叫裡的 noindex=True
             3. 把下面的列表取消註解，每篇文章建立 /notes/<slug>/index.html
             4. public/sitemap.xml 與 robots.txt 一併更新
        -->
        <!--
        <ul class="note-list">
          <li class="note-list__item"><a href="/notes/first-post/">
            <span class="note-list__head">
              <span class="note-list__date mono-sm">2026.10</span>
              <span class="note-list__title h3">文章標題</span>
            </span>
            <p class="note-list__excerpt body-sm">一句話摘要。</p>
          </a></li>
        </ul>
        -->
'''
    '      </div>\n'
    '    </section>\n') + FOOTER

write("public/notes/index.html", notes)
print("done")

# ==========================================================================
# Dashboard（私人儀表板）
#
# 刻意與個人網站脫鉤：不用 head()/header()/FOOTER，也不載入 tokens.css、
# site.css、site.js，而是自帶 assets/css/dashboard.css 與 assets/js/dashboard.js。
# 網站之後改版不會牽動這一頁；這一頁全用黑體、講求資訊密度，不套學術門面的規範。
#
# 不放進 NAV、帶 noindex、robots.txt 也擋掉。網址直接打 /dashboard（或 /dash）。
#
# 現在是靜態的連結啟動器；三個資料面板先顯示空狀態，等實驗室電腦的後端
# （Cloudflare Tunnel → api.hungyi-tw.net）接上後由 dashboard.js 填入。
# 後端該回傳什麼格式寫在 docs/DASHBOARD.md。
# ==========================================================================

# 連結磚的 icon：Tabler Icons 3.31.0 outline（MIT，https://tabler.io/icons），24×24 線條圖。
# 只抄需要的路徑進來，不裝套件、不連外部網站。要加新的就從那裡複製 <path> 的 d。
DASH_ICONS = {
    "world": [
        "M3 12a9 9 0 1 0 18 0a9 9 0 0 0 -18 0",
        "M3.6 9h16.8",
        "M3.6 15h16.8",
        "M11.5 3a17 17 0 0 0 0 18",
        "M12.5 3a17 17 0 0 1 0 18",
    ],
    "layout-kanban": [
        "M4 4l6 0",
        "M14 4l6 0",
        "M4 8m0 2a2 2 0 0 1 2 -2h2a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-2a2 2 0 0 1 -2 -2z",
        "M14 8m0 2a2 2 0 0 1 2 -2h2a2 2 0 0 1 2 2v2a2 2 0 0 1 -2 2h-2a2 2 0 0 1 -2 -2z",
    ],
    "id-badge-2": [
        "M7 12h3v4h-3z",
        "M10 6h-6a1 1 0 0 0 -1 1v12a1 1 0 0 0 1 1h16a1 1 0 0 0 1 -1v-12a1 1 0 0 0 -1 -1h-6",
        "M10 3m0 1a1 1 0 0 1 1 -1h2a1 1 0 0 1 1 1v3a1 1 0 0 1 -1 1h-2a1 1 0 0 1 -1 -1z",
        "M14 16h2",
        "M14 12h4",
    ],
    "school": [
        "M22 9l-10 -4l-10 4l10 4l10 -4v6",
        "M6 10.6v5.4a6 3 0 0 0 12 0v-5.4",
    ],
    "plant-2": [
        "M2 9a10 10 0 1 0 20 0",
        "M12 19a10 10 0 0 1 10 -10",
        "M2 9a10 10 0 0 1 10 10",
        "M12 4a9.7 9.7 0 0 1 2.99 7.5",
        "M9.01 11.5a9.7 9.7 0 0 1 2.99 -7.5",
    ],
    "key": [
        "M16.555 3.843l3.602 3.602a2.877 2.877 0 0 1 0 4.069l-2.643 2.643a2.877 2.877 0 0 1 -4.069 0l-.301 -.301l-6.558 6.558a2 2 0 0 1 -1.239 .578l-.175 .008h-1.172a1 1 0 0 1 -.993 -.883l-.007 -.117v-1.172a2 2 0 0 1 .467 -1.284l.119 -.13l.414 -.414h2v-2h2v-2l2.144 -2.144l-.301 -.301a2.877 2.877 0 0 1 0 -4.069l2.643 -2.643a2.877 2.877 0 0 1 4.069 0z",
        "M15 9h.01",
    ],
    "presentation": [
        "M3 4l18 0",
        "M4 4v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2 -2v-10",
        "M12 16l0 4",
        "M9 20l6 0",
        "M8 12l3 -3l2 2l3 -3",
    ],
    "chart-pie": [
        "M10 3.2a9 9 0 1 0 10.8 10.8a1 1 0 0 0 -1 -1h-6.8a2 2 0 0 1 -2 -2v-7a.9 .9 0 0 0 -1 -.8",
        "M15 3.5a9 9 0 0 1 5.5 5.5h-4.5a1 1 0 0 1 -1 -1v-4.5",
    ],
    "receipt": [
        "M5 21v-16a2 2 0 0 1 2 -2h10a2 2 0 0 1 2 2v16l-3 -2l-2 2l-2 -2l-2 2l-2 -2l-3 2m4 -14h6m-6 4h6m-2 4h2",
    ],
}


# 要加新連結就改這個清單，然後重跑產生器。
# 欄位：中文名稱, 英文名稱, 網址, 顯示的網域, 中文說明, 英文說明, 標籤中文, 標籤英文
DASH_LINKS = [
    ("world", "blue", "個人網站", "Personal site", "https://hungyi-tw.net/", "hungyi-tw.net",
     "研究、發表、教學與開發的公開門面。",
     "The public front for research, presentations, teaching and builds.", "", ""),
    ("layout-kanban", "violet", "專案管理", "Projects", "https://projects.hungyi-tw.net/", "projects.hungyi-tw.net",
     "自架的專案與任務追蹤。",
     "Self-hosted project and task tracking.", "自架", "Self-hosted"),
    ("id-badge-2", "teal", "履歷系統", "CV builder", "https://foliowl.hungyi-tw.net/", "foliowl.hungyi-tw.net",
     "foliowl：版本化的經歷庫與學術履歷產生器。",
     "foliowl: a versioned experience archive and academic CV builder.",
     "自架", "Self-hosted"),
    ("school", "orange", "貓頭鷹教檢", "Owl Teacher Exam", "https://ian933024.github.io/teacher_exam/notes/#/",
     "ian933024.github.io",
     "教師資格考的筆記與複習工具。",
     "Notes and revision tool for the teacher certification exam.", "", ""),
    ("plant-2", "green", "農園管理", "Garden", "https://garden.hungyi-tw.net/", "garden.hungyi-tw.net",
     "農園的管理系統，需登入。",
     "Garden management system. Sign-in required.",
     "自架", "Self-hosted"),
    # 以下都是 Google 上的私人檔案：網址會跟著公開 repo 曝光，安全完全靠 Google 的
    # 共用設定。務必維持「限制存取」，不要改成「知道連結的任何人」。
    ("key", "red", "密碼本", "Password sheet",
     "https://docs.google.com/spreadsheets/d/1InUixg8SxBG9a3TpHuBSpj2uEVCcyUcnoZn4xF9OMgQ/edit",
     "docs.google.com",
     "個人帳號密碼整理的試算表，需登入 Google。",
     "Spreadsheet of personal account credentials. Requires Google sign-in.",
     "Google 試算表", "Google Sheets"),
    ("presentation", "pink", "實驗室 meeting 簡報", "Lab meeting slides",
     "https://drive.google.com/drive/folders/1Uns6sUlK_I_xnMAtGI1djibGdCFnG62J",
     "drive.google.com",
     "實驗室 meeting 的簡報資料夾，需登入 Google。",
     "Folder of lab meeting slides. Requires Google sign-in.",
     "Google 雲端", "Google Drive"),
    ("chart-pie", "gold", "個人資產統計", "Personal assets",
     "https://docs.google.com/spreadsheets/d/165ejiYBaud9thtQy3Ik8x67ln7EKzKsWmmSlHnjG954/edit",
     "docs.google.com",
     "個人資產的統計試算表，需登入 Google。",
     "Spreadsheet tracking personal assets. Requires Google sign-in.",
     "Google 試算表", "Google Sheets"),
    ("receipt", "blue", "交大報銷記錄表", "NYCU reimbursements",
     "https://docs.google.com/spreadsheets/d/1geOx7MB7JZ5WzYLzpiELC8g3_DRjtCYGHvRCPE8Vs5k/edit",
     "docs.google.com",
     "交大報銷項目的記錄試算表。",
     "Spreadsheet of NYCU reimbursement records.",
     "Google 試算表", "Google Sheets"),
]

# 資料面板：(slot, 中文標題, 英文標題)。slot 對應後端 JSON 的鍵與 dashboard.js 的 SHAPES。
DASH_PANELS = [
    ("projects",  "專案追蹤", "Projects"),
    ("deadlines", "近期截止", "Deadlines"),
    ("services",  "系統狀態", "System status"),
]

DASH_BOOT = """<script>
    /* 在畫面繪製前套用語言與主題，避免閃一下。偏好與個人網站共用同一組 localStorage 鍵。 */
    (function () {
      var r = document.documentElement;
      try {
        var l = localStorage.getItem('lang');
        if (l !== 'zh' && l !== 'en') l = /^zh/i.test(navigator.language || '') ? 'zh' : 'en';
        r.setAttribute('data-lang', l);
        r.setAttribute('lang', l === 'en' ? 'en' : 'zh-Hant-TW');
        var t = localStorage.getItem('theme');
        if (t === 'light' || t === 'dark') r.setAttribute('data-theme', t);
      } catch (e) {}
    })();
  </script>"""


def dash_icon(name, tone):
    paths = ''.join('<path d="' + d + '"/>' for d in DASH_ICONS[name])
    return ('<span class="d-icon" data-tone="' + tone + '" aria-hidden="true">'
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-linecap="round" stroke-linejoin="round">' + paths + '</svg></span>')


def dash_tile(item):
    icon, tone, title_zh, title_en, href, host, desc_zh, desc_en, tag_zh, tag_en = item
    external = not href.startswith(SITE)
    attrs = ' target="_blank" rel="noopener"' if external else ''
    chip = ('<span class="d-chip">' + t(tag_zh, tag_en) + '</span>') if tag_zh else ''
    return ('          <li><a class="d-tile" href="' + href + '"' + attrs + '>\n'
            '            ' + dash_icon(icon, tone) + '\n'
            '            <span class="d-tile__body">\n'
            '            <span class="d-tile__top">\n'
            '              <span class="d-tile__name">' + t(title_zh, title_en) + '</span>\n'
            '              <span class="d-tile__arrow" aria-hidden="true">↗</span>\n'
            '            </span>\n'
            '            <span class="d-tile__desc">' + t(desc_zh, desc_en) + '</span>\n'
            '            <span class="d-tile__foot mono"><span class="d-tile__host">' + host + '</span>' + chip + '</span>\n'
            '            </span>\n'
            '          </a></li>')


def dash_panel(slot, title_zh, title_en):
    return ('        <section class="d-panel" data-dash-panel="' + slot + '" aria-labelledby="p-' + slot + '">\n'
            '          <header class="d-panel__head">\n'
            '            <h3 class="d-panel__title" id="p-' + slot + '">' + t(title_zh, title_en) + '</h3>\n'
            '            <span class="d-count mono" data-dash-count="' + slot + '"></span>\n'
            '          </header>\n'
            '          <ul class="d-list" data-dash-slot="' + slot + '"></ul>\n'
            '          <p class="d-empty">' + t('接上後端後顯示', 'Shown once the backend is connected') + '</p>\n'
            '        </section>')


dashboard = (
    '<!DOCTYPE html>\n'
    '<html lang="zh-Hant-TW" data-lang="zh"\n'
    '      data-title-zh="儀表板" data-title-en="Dashboard">\n'
    '<head>\n'
    '  <meta charset="utf-8">\n'
    '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
    '  <title>儀表板</title>\n'
    '  <meta name="robots" content="noindex, nofollow">\n'
    '  <meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">\n'
    '  <meta name="theme-color" content="#171a1f" media="(prefers-color-scheme: dark)">\n'
    '  <link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
    '  <link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600&amp;display=swap">\n'
    '  <link rel="stylesheet" href="' + asset('/assets/css/dashboard.css') + '">\n'
    '  ' + DASH_BOOT + '\n'
    '</head>\n'
    '<body>\n'
    '  <a class="skip-link" href="#main">' + t('跳到主要內容', 'Skip to content') + '</a>\n'
    '  <header class="d-bar">\n'
    '    <div class="d-wrap d-bar__inner">\n'
    '      <h1 class="d-bar__title">' + t('儀表板', 'Dashboard') + '</h1>\n'
    '      <span class="d-status" role="status">\n'
    '        <span class="d-dot" data-dash-dot data-state="static" aria-hidden="true"></span>\n'
    '        <span data-dash-text>' + t('靜態模式', 'Static mode') + '</span>\n'
    '      </span>\n'
    '      <span class="d-bar__spacer"></span>\n'
    '      <time class="d-bar__clock mono" data-dash-clock></time>\n'
    '      <div class="d-bar__tools">\n'
    '        <button class="d-btn" type="button" data-lang-toggle>EN</button>\n'
    '        <button class="d-btn" type="button" data-theme-toggle>' + t('深色', 'Dark') + '</button>\n'
    '      </div>\n'
    '    </div>\n'
    '  </header>\n\n'
    '  <main id="main" class="d-wrap d-main">\n'
    '    <section class="d-section" aria-labelledby="s-links">\n'
    '      <div class="d-section__head">\n'
    '        <h2 class="d-section__title" id="s-links">' + t('工具與服務', 'Tools and services') + '</h2>\n'
    '        <span class="d-count mono">' + str(len(DASH_LINKS)) + '</span>\n'
    '      </div>\n'
    '      <ul class="d-tiles">\n'
    + "\n".join(dash_tile(x) for x in DASH_LINKS) + '\n'
    '      </ul>\n'
    '    </section>\n\n'
    '    <section class="d-section" aria-labelledby="s-data">\n'
    '      <div class="d-section__head">\n'
    '        <h2 class="d-section__title" id="s-data">' + t('實驗室', 'Lab') + '</h2>\n'
    '      </div>\n'
    '      <div class="d-panels">\n'
    + "\n".join(dash_panel(*p) for p in DASH_PANELS) + '\n'
    '      </div>\n'
    '    </section>\n'
    '  </main>\n\n'
    '  <footer class="d-wrap">\n'
    '    <div class="d-foot">\n'
    '      <span>' + t('僅供自用 · 不收錄於搜尋引擎', 'Private · not indexed') + '</span>\n'
    '      <a href="/">hungyi-tw.net</a>\n'
    '    </div>\n'
    '  </footer>\n\n'
    '  <script src="' + asset('/assets/js/dashboard.js') + '" defer></script>\n'
    '</body>\n'
    '</html>\n'
)

write("public/dashboard/index.html", dashboard)
