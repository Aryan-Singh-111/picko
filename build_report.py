from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, KeepTogether
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor

OUT = "PICKO_Progress_Report.pdf"
PAGE_W, PAGE_H = A4
INK = HexColor('#17233b')
TEAL = HexColor('#0d8b82')
PALE = HexColor('#eaf7f5')
MUTED = HexColor('#58657a')
GOLD = HexColor('#f1a34a')

doc = SimpleDocTemplate(OUT, pagesize=A4, rightMargin=19*mm, leftMargin=19*mm,
                        topMargin=19*mm, bottomMargin=18*mm,
                        title="PICKO Progress Report", author="PICKO Project")
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='CoverTitle', parent=styles['Title'], fontName='Helvetica-Bold',
    fontSize=37, leading=42, textColor=INK, alignment=TA_LEFT, spaceAfter=8*mm))
styles.add(ParagraphStyle(name='Subtitle', parent=styles['Normal'], fontSize=15, leading=22,
    textColor=MUTED, spaceAfter=8*mm))
styles.add(ParagraphStyle(name='Section', parent=styles['Heading1'], fontName='Helvetica-Bold',
    fontSize=19, leading=23, textColor=INK, spaceBefore=2*mm, spaceAfter=5*mm, keepWithNext=True))
styles.add(ParagraphStyle(name='Subsection', parent=styles['Heading2'], fontName='Helvetica-Bold',
    fontSize=12.5, leading=16, textColor=TEAL, spaceBefore=4*mm, spaceAfter=2*mm, keepWithNext=True))
styles.add(ParagraphStyle(name='BodyX', parent=styles['BodyText'], fontName='Helvetica',
    fontSize=9.5, leading=14.4, textColor=INK, spaceAfter=3*mm))
styles.add(ParagraphStyle(name='SmallX', parent=styles['BodyText'], fontSize=8.2, leading=11.5,
    textColor=MUTED, spaceAfter=2*mm))
styles.add(ParagraphStyle(name='BulletX', parent=styles['BodyText'], fontSize=9.2, leading=13.5,
    leftIndent=12, firstLineIndent=-8, bulletIndent=0, textColor=INK, spaceAfter=2*mm))
styles.add(ParagraphStyle(name='Callout', parent=styles['BodyText'], fontSize=10, leading=15,
    textColor=INK, backColor=PALE, borderColor=TEAL, borderWidth=0.7, borderPadding=9,
    leftIndent=5, rightIndent=5, spaceBefore=2*mm, spaceAfter=4*mm))
styles.add(ParagraphStyle(name='Ref', parent=styles['BodyText'], fontSize=8.4, leading=12,
    leftIndent=14, firstLineIndent=-14, textColor=INK, spaceAfter=3*mm, wordWrap='CJK'))
styles.add(ParagraphStyle(name='DiagramText', parent=styles['BodyText'], fontName='Helvetica-Bold',
    fontSize=9.2, leading=12, textColor=INK, alignment=TA_CENTER))
styles.add(ParagraphStyle(name='ArrowText', parent=styles['BodyText'], fontName='Helvetica-Bold',
    fontSize=13, leading=16, textColor=TEAL, alignment=TA_CENTER, spaceAfter=1*mm))

def P(text, style='BodyX'):
    return Paragraph(text, styles[style])

def bullet(text):
    return Paragraph('• ' + text, styles['BulletX'])

def diagram_box(text, background=PALE):
    box = Table([[P(text, 'DiagramText')]], colWidths=[78*mm])
    box.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,-1),background),
        ('BOX',(0,0),(-1,-1),.8,TEAL),
        ('LEFTPADDING',(0,0),(-1,-1),7),
        ('RIGHTPADDING',(0,0),(-1,-1),7),
        ('TOPPADDING',(0,0),(-1,-1),7),
        ('BOTTOMPADDING',(0,0),(-1,-1),7),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
    ]))
    return box

def two_box_row(left, right):
    row = Table([[left, right]], colWidths=[83*mm, 83*mm], hAlign='LEFT')
    row.setStyle(TableStyle([
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),
        ('LEFTPADDING',(0,0),(-1,-1),3),
        ('RIGHTPADDING',(0,0),(-1,-1),3),
        ('TOPPADDING',(0,0),(-1,-1),2),
        ('BOTTOMPADDING',(0,0),(-1,-1),2),
    ]))
    return row

def page(canvas, doc):
    canvas.saveState()
    w, h = A4
    if doc.page > 1:
        canvas.setStrokeColor(HexColor('#dce4ec'))
        canvas.setLineWidth(.5)
        canvas.line(19*mm, h-13*mm, w-19*mm, h-13*mm)
        canvas.setFont('Helvetica-Bold', 8)
        canvas.setFillColor(TEAL)
        canvas.drawString(19*mm, h-10*mm, 'PICKO  /  PROGRESS REPORT')
    canvas.setStrokeColor(HexColor('#dce4ec'))
    canvas.line(19*mm, 13*mm, w-19*mm, 13*mm)
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(19*mm, 8*mm, 'Project report • 17 December 2026')
    canvas.drawRightString(w-19*mm, 8*mm, f'{doc.page}')
    canvas.restoreState()

story=[]
# Cover
story += [Spacer(1, 25*mm), P('PROJECT<br/>PROGRESS REPORT','CoverTitle'),
          P('PICKO — Pick. Roll. Enjoy.','Subtitle')]
cover_box = Table([[P('<b>Project focus</b><br/>A cross-category entertainment discovery website that helps people narrow choices or let a random roll select one.','BodyX')]], colWidths=[160*mm])
cover_box.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('BOX',(0,0),(-1,-1),.8,TEAL),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),12),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
story += [Spacer(1, 7*mm),cover_box,Spacer(1,12*mm),
          P('<b>Prepared from the supplied PICKO website source files</b><br/>Progress snapshot • 17 December 2026','BodyX'),
          P('Scope: current implementation, research context, available data, and a proposed development and evaluation roadmap.','SmallX'),
          Spacer(1, 35*mm), P('ABSTRACT  ·  INTRODUCTION  ·  LITERATURE REVIEW  ·  ROADMAP  ·  CONCLUSION  ·  REFERENCES','SmallX'),PageBreak()]

story += [P('Abstract','Section'),
P('PICKO is a web-based entertainment discovery project designed to reduce the effort involved in choosing something to watch, hear, play, read, or attend. The supplied implementation presents seven categories—movies and series, music, games, short videos, podcasts, books, and events—and supports both a filter-based “Choose” path and a chance-based “Roll” path. A mood selector, search, recommendation cards, detail panels, watchlist, and outbound provider links form the main user journey. The front end is built with HTML, CSS, and JavaScript; a small Python HTTP server exposes discovery, search, details, status, and aggregate activity endpoints.', 'BodyX'),
P('At this progress stage, PICKO is best described as a multi-source discovery and choice-support prototype, rather than a trained personalized recommender. Its current results rely on category rules, provider feeds and searches, sample content, and random selection. Music, podcasts, games, and books have live catalog or chart integrations; films and series use TVmaze and Wikipedia when a TMDB key is absent; wider Shorts and in-app event discovery depend on optional API keys. The project has no unified, labeled cross-category dataset. A local JSON file stores aggregate item activity, while saved items and profile preferences remain in the visitor’s browser.', 'BodyX'),
P('The proposed next phase is to stabilize data provenance and consent, design a small event schema, and run a usability pilot. A MovieLens benchmark can support an isolated movie-ranking experiment, but cannot train PICKO across all seven categories. Any later personalization should use explicit preferences and appropriately collected, minimized interaction data. Evaluation should cover task completion, perceived usefulness, diversity, and operational reliability, alongside ranking metrics where labeled data are available.','BodyX'),
P('<b>Keywords:</b> entertainment discovery; recommender systems; context-aware filtering; hybrid discovery; user experience; data roadmap.','Callout'),

P('1. Introduction','Section'),
P('Online services offer large catalogs, but an abundance of options can make choosing time-consuming. Recommender systems address this problem by helping people identify potentially useful items from a larger collection [1]. PICKO applies this idea to everyday entertainment choices and brings multiple media types into one interface. Its design goal is deliberately lightweight: users can specify a mood or category filters, browse current suggestions, or hand the decision to a roll.', 'BodyX'),
P('The project’s central question is: <i>Can a simple, cross-category interface make entertainment discovery quicker and more enjoyable while keeping the source and limits of each recommendation clear?</i> The current product provides the interface and data plumbing needed to investigate this question. It is not yet evidence that PICKO improves decision time or satisfaction; those outcomes require evaluation with users.', 'BodyX'),
P('1.1 Objectives','Subsection'),
bullet('Bring seven entertainment categories into one consistent website experience.'),
bullet('Offer two choice styles: filters that narrow candidates and a roll that selects among suggestions.'),
bullet('Use provider-supplied metadata where available and avoid inventing ratings, counts, prices, or availability.'),
bullet('Establish a privacy-conscious data and evaluation plan before introducing learned personalization.'),
          P('1.2 Current project status','Subsection'),
P('The project includes responsive page templates, a homepage, category views, a mood picker, a watchlist, category filters, recommendation cards, and a local Python API. Provider adapters in <i>providers.py</i> fetch and normalize external discovery data, with short-lived caching and environment-based secrets. The README documents that the local API must be run for live discovery and activity collection; a static host can serve pages but cannot run this Python service. A local sign-in/profile control is not account authentication, and a multi-user activity service would require deployment with persistent storage. These distinctions are important when assessing readiness.', 'BodyX')]

story += [P('2. Literature Review','Section'),
P('2.1 Recommendation approaches and the PICKO fit','Subsection'),
P('The literature commonly distinguishes content-based approaches, which use item attributes and a person’s stated or inferred interests; collaborative approaches, which use patterns across users’ interactions; and hybrid systems that combine evidence sources [1, 2]. These methods have different data requirements. Content metadata can support filtering before a system has many users, while collaborative filtering depends on sufficient interaction history and can struggle with sparse feedback or new users/items [2, 3].', 'BodyX'),
P('PICKO currently fits the content- and context-driven end of this spectrum. Its categories expose attributes such as genre, language, mood, activity, runtime, price, location, and group type. These can support transparent filtering and ranking rules. The product also includes a roll mode, which provides a low-effort decision mechanism but should not be mistaken for a learned prediction of personal taste. User choice and contextual controls are a sound starting point because they can provide useful discovery without requiring an extensive personal history.', 'BodyX'),
P('2.2 Hybrid data and system design','Subsection'),
P('A hybrid system may combine different recommendation techniques or evidence sources to offset the limitations of any one source [2]. PICKO already combines provider data, local category seeds, user-entered search terms, filter selections, and aggregate activity. This is a practical integration pattern, but the sources do not yet form a common quality-controlled dataset. Provider fields vary, APIs impose quotas, coverage differs by category and region, and ratings or availability may be absent. The project’s policy of leaving missing facts blank is preferable to filling gaps with unsupported values.', 'BodyX'),
P('Research on recommender evaluation cautions against judging a system only by prediction accuracy. Recommendation quality can also involve novelty, diversity, coverage, perceived usefulness, and user satisfaction [3, 4]. A highly ranked list may still fail if it repeats familiar items or makes the choice process harder. This matters to PICKO because its “Roll” feature is intended to reduce decision effort, while “Choose” aims to provide control. Evaluation should therefore measure both the quality of outcomes and the experience of reaching a decision.', 'BodyX'),
P('2.3 Evaluation and evidence gaps','Subsection'),
P('Offline evaluation uses stored interaction data to compare methods, but its results can depend on how that data was collected and split. It may not fully predict behavior in a live interface [4]. A systematic review of recent recommender evaluation studies found offline experiments prevalent, with online evaluation often used alongside them; it also notes concentration on a small set of datasets and metrics [5]. For PICKO, public benchmark data can help test ranking code, but a modest task-based user study is needed to check the interface and decision-support claim.', 'BodyX'),
P('The current aggregate counter is useful for checking that activity endpoints work, but it is not a preference dataset: the local service stores category/title counts and does not preserve a user-level history or distinguish action totals in its ranking calculation. It cannot support reliable personalized learning or causal claims. The project should first document what is recorded, obtain appropriate consent for any broader study, and specify retention and deletion rules.', 'BodyX'),
P('2.4 Implications for PICKO','Subsection'),
P('The research suggests a staged approach: begin with explainable category/context rules and provider evidence; build a carefully governed interaction dataset only if needed; compare candidate ranking methods against an appropriate benchmark; and validate the resulting experience with users. Accuracy metrics should be paired with diversity and experience measures. MovieLens is a useful movie-only public benchmark maintained by GroupLens [6], but it does not represent music, events, books, or PICKO’s regional, mood, and group context. No single public dataset should be presented as the dataset for the whole application.', 'BodyX'),
P('<b>Research gap:</b> The supplied project files do not report user-study results, ranking benchmarks, or a trained preference model. The roadmap therefore treats these as future work rather than completed findings.','Callout')]

story += [P('3. Proposed Roadmap and Dataset','Section'),
P('The roadmap below starts from the working prototype described in the repository and prioritizes sound data, reliable operation, and measurable user outcomes. Timing is indicative; each stage should end with a reviewable deliverable.','BodyX')]

rows = [
 [P('<b>Stage</b>','SmallX'),P('<b>Work and deliverable</b>','SmallX'),P('<b>Evidence of completion</b>','SmallX')],
 [P('<b>1. Baseline</b><br/>Weeks 1–2','SmallX'),P('Document the live/static modes, provider coverage, fields, fallbacks, API limits, and known errors. Establish a stable deployment configuration and preserve provider attribution.','SmallX'),P('Provider matrix; reproducible setup; baseline smoke checklist.','SmallX')],
 [P('<b>2. Data and privacy</b><br/>Weeks 3–4','SmallX'),P('Define a minimal event schema for views, selections, saves, filter use, and roll outcomes. Separate event types, avoid direct identifiers, add consent and retention choices, and document the local-storage and server boundary.','SmallX'),P('Data dictionary; privacy notice; test event records with deletion/retention rules.','SmallX')],
 [P('<b>3. User pilot</b><br/>Weeks 5–7','SmallX'),P('Run a small task-based study comparing Choose and Roll for common scenarios. Ask participants to find an item, record task time and completion, then collect a brief usefulness/ease rating and qualitative feedback.','SmallX'),P('Study protocol; anonymized summary; prioritized usability fixes.','SmallX')],
 [P('<b>4. Ranking prototype</b><br/>Weeks 8–10','SmallX'),P('Keep provider retrieval separate from ranking. Prototype transparent scoring using selected mood/filter match, freshness, and diversity. Benchmark a movie-only collaborative baseline with MovieLens; do not mix it with live provider logs.','SmallX'),P('Versioned ranking rules; offline metrics; comparison with current ordering.','SmallX')],
 [P('<b>5. Controlled iteration</b><br/>Weeks 11–12','SmallX'),P('After stability and sufficient consented traffic, compare the current and revised experience with a small controlled rollout. Review recommendation quality, task experience, errors, provider quota behavior, and data quality.','SmallX'),P('Evaluation report; decision to keep, revise, or roll back changes.','SmallX')],
]
tbl=Table(rows,colWidths=[31*mm,91*mm,41*mm],repeatRows=1,hAlign='LEFT')
tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),INK),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.35,HexColor('#cdd7e2')),('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,1),(-1,-1),colors.white),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,HexColor('#f5f8fb')]),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
story += [tbl,Spacer(1,5*mm),P('3.1 Dataset plan','Subsection'),
P('<b>Current live data:</b> The adapters request catalog, chart, search, or event data from external providers. They are runtime sources, not a bundled research dataset, and their availability and fields depend on provider terms, region, API keys, and quotas. The supplied README names Apple feeds for music and podcasts, Steam for games, Open Library for books, TVmaze and Wikipedia for some screen metadata, and optional TMDB, YouTube Data API, and Ticketmaster integrations. Local sample arrays in <i>data.js</i> seed the interface; they should not be treated as measured user data.', 'BodyX'),
P('<b>Current activity:</b> The local server writes anonymous aggregate category/title activity to <i>popularity.json</i>. Watchlist and profile data stay in the browser. There is no unified interaction dataset, no recorded demographic profile, and no user-level training history in the supplied implementation. These are project observations, not claims about external provider storage.', 'BodyX'),
P('<b>Proposed benchmark:</b> Use the stable GroupLens MovieLens 32M dataset for a bounded movie-ranking experiment [15, 16]. Its 32,000,204 ratings cover 87,585 movies and 200,948 users, collected through 12 October 2023. It is suitable for a reproducible movie-only baseline if its use conditions are followed. It does not represent all seven PICKO categories, Indian/local event availability, mood, or group context. Do not substitute the changing “latest” feed for publishable results: GroupLens explicitly says those feeds are not appropriate for research reporting.', 'BodyX'),
P('<b>Proposed PICKO study data:</b> For a usability pilot, collect only events required to answer the study questions: pseudonymous session identifier, category, filter/roll mode, item identifier, event type, timestamp at suitable granularity, and task outcome/brief rating. Avoid collecting names, email, precise location, or unnecessary free text. Keep provider metadata separate from study events, set a deletion schedule, and publish aggregate results only. This dataset should be collected only after the study protocol and consent information are in place.', 'BodyX')]

story += [P('4. Evaluation Plan','Section'),
P('A first evaluation should answer whether PICKO helps a participant complete a realistic entertainment-choice task and whether the interface is understandable. Recruit a small, clearly described pilot sample and treat its results as exploratory. Give each participant comparable tasks in both modes, rotate task order where practical, and record task completion, elapsed time, number of interactions, and whether the final suggestion was accepted or saved. After each task, collect a short ease/usefulness rating and a free-response comment.', 'BodyX'),
P('For ranking experiments using MovieLens, reserve a reproducible test split and compare the proposed method with simple baselines such as popularity and a standard collaborative method. Report a top-k ranking metric such as NDCG@k or Precision@k together with coverage and intra-list diversity. State the dataset version, filtering choices, split procedure, and baseline. Offline scores are evidence about the benchmark task, not proof of live satisfaction [4].', 'BodyX'),
P('For a later live comparison, define the primary outcome before rollout (for example, task completion or acceptance of a suggestion) and monitor guardrails such as error rates, repeat exposure, category coverage, and provider failures. Avoid conclusions from very small or biased samples. Compare like-for-like tasks and keep interface differences interpretable. Report limitations, including self-selection, region-specific provider results, and the gap between experimental tasks and everyday use.', 'BodyX'),
P('4.1 Suggested success indicators','Subsection'),
bullet('Usability: task completion rate, median time to a satisfactory choice, and participant-rated ease.'),
bullet('Discovery quality: acceptance/save rate, catalog coverage, and variety of categories or item attributes shown.'),
bullet('Recommendation quality (benchmark only): NDCG@k or Precision@k, alongside coverage and diversity.'),
bullet('Operational quality: successful provider responses, freshness, missing-field rates, latency, and quota/error incidence.'),
P('Success thresholds should be set after a baseline is measured, rather than invented in advance. A useful first milestone is a report that includes sample size, procedure, descriptive results, and limitations.','Callout'),

P('5. Target Users and Usage Context','Section'),
P('The project’s intended audience can be inferred from its interface and user journey, but the supplied repository contains no formal market study or participant profile. The report therefore treats these as design hypotheses, not validated demographic findings. The primary situation is a person with leisure time and a broad intention—“something to watch,” “music for my mood,” or “an activity for tonight”—but without a specific item already chosen. PICKO aims to reduce the effort from that broad intention to a shortlist and a next action.', 'BodyX'),
P('<b>Individual explorer:</b> A visitor browsing independently wants either quick inspiration or a way to narrow a large catalogue using category-specific preferences. The filter path supports deliberate selection; the roll path offers low-effort surprise. <b>Household or friend group:</b> Several people may need to agree on a film, game, or local activity. The website includes a Group Roll/invite concept, but the supplied documentation does not describe a complete multi-person preference aggregation or consensus algorithm. It should be presented as a facilitation feature, not as a solved group-recommendation system [13].', 'BodyX'),
P('<b>Cross-category browser:</b> A visitor may be open to multiple forms of entertainment and benefit from one homepage with seven options. Mood can act as a common starting point, while the actual metadata remain category-specific. <b>Regional user:</b> The README sets India as the default region and lists Indian service destinations and city filters; this makes local relevance an intended product direction, not evidence that current provider coverage is complete across every Indian city.', 'BodyX'),
P('A future pilot should verify whether these situations are real, which segments value random choice, how people interpret “mood,” and what accessibility or language preferences affect usage. Recruitment should not assume that all visitors want personalization or that a single interface is equally useful to all ages, regions, or abilities.', 'BodyX'),
PageBreak(),

P('6. Problem Analysis and Project Boundaries','Section'),
P('PICKO targets <b>decision friction</b> in entertainment discovery: the time and effort needed to convert a general leisure need into one acceptable option. Three practical frictions motivate the design. First, discovery is distributed across separate providers and category-specific catalogues. Second, people may not know the exact title or creator they want, so conventional search is not enough. Third, relevant constraints differ by activity: group size and runtime for a film, device and price for a game, or city and date for an event. The project creates a common entry point while preserving category-specific choice criteria.', 'BodyX'),
P('The project should not claim that “too much choice always harms users.” Choice-overload evidence is conditional and mixed: large assortments can help when people know what they want, while complexity, preference uncertainty, task difficulty, and decision goals can alter whether more options help or hinder [8–10]. PICKO’s defensible research proposition is narrower: a curated shortlist, explicit filters, and a user-controlled random mode may make some everyday choices easier. Whether they do so must be tested.', 'BodyX'),
P('<b>In scope:</b> discovery interface, category filters, mood selection, provider-backed metadata where available, shortlists, details, outbound links, local watchlist/profile behavior, and aggregate project activity in the local server mode. <b>Out of scope at this stage:</b> hosting or streaming copyrighted content, guaranteeing a title is free or available in a given subscription, building a universal cross-category taste model, providing verified real-time event coverage without a configured provider, and offering production-grade multi-user identity or group consensus.', 'BodyX'),
P('The website is a discovery layer, not a content provider. Availability, price, age guidance, and viewing rights must be confirmed at the destination. This boundary supports legal discovery and prevents the project from overstating what it knows about third-party catalogues or user preferences.', 'BodyX'),
PageBreak(),

P('7. Aim, Objectives, Questions, and Scope','Section'),
P('<b>Aim:</b> To design and evaluate a playful, cross-category web experience that helps visitors move from an open-ended entertainment need to a satisfactory next step using either explicit preferences or a low-effort random choice.', 'BodyX'),
P('<b>Objectives:</b> (1) Provide a unified home for seven entertainment categories. (2) Elicit only the contextual constraints useful to each category. (3) Offer both “Choose” and “Roll” decision paths. (4) Present source-backed item information and a clear provider hand-off. (5) establish a responsible path to measure usability and recommendation quality without collecting unnecessary personal information.', 'BodyX'),
P('<b>Research questions:</b><br/>RQ1: Do visitors complete a defined entertainment-choice task more easily with PICKO than with unstructured browsing?<br/>RQ2: How do filter-based choice and random roll differ in perceived control, task time, satisfaction, and willingness to accept a suggestion?<br/>RQ3: Which category/context features (mood, genre, time, group, location, or cost) do visitors actually use?<br/>RQ4: Can a small, explainable ranking rule improve relevance without reducing variety or overstating data quality?', 'BodyX'),
P('<b>Scope of evidence:</b> The current repository proves that an interface and integration prototype exist; it does not prove a reduction in decision time or an improvement in satisfaction. No user study, deployment-scale reliability test, benchmark comparison, or trained cross-category model is included in the supplied materials. Accordingly, all benefit statements in this report are project hypotheses and evaluation objectives, not measured outcomes.', 'BodyX'),
P('<b>Key terms:</b> A <i>candidate</i> is an item returned by a provider or local seed list; a <i>filter</i> is a visitor-selected constraint; a <i>roll</i> is a random selection from the displayed candidate set; a <i>recommendation</i> is an item surfaced as potentially suitable. “Personalized” should be reserved for behavior demonstrably adapted to an individual; PICKO currently supports explicit context and local preferences rather than learned personalization.', 'BodyX'),
PageBreak(),

P('8. Proposed User Journey and Decision Flow','Section'),
P('The project’s core flow is short by design. A visitor arrives at the homepage as a guest or with a local profile, chooses a category or starts from the mood board, then either applies filters or asks the website to roll. The result is a short list and a selected-item detail view. From there the visitor can save the item, rate it, select another option, or follow a legal outbound discovery link. The mood board extends the same idea across categories by highlighting a row of suggested activities for a chosen mood [7].', 'BodyX')]
diagram = Table([
    [diagram_box('Homepage or Mood Board')],
    [P('↓', 'ArrowText')],
    [diagram_box('Choose a category and set mood / context')],
    [P('↓', 'ArrowText')],
    [two_box_row(diagram_box('CHOOSE<br/>Set filters and browse matches'), diagram_box('ROLL<br/>Show a small set; random pick'))],
    [P('↓', 'ArrowText')],
    [two_box_row(diagram_box('Review and select a suitable item'), diagram_box('Refresh, roll again, or open details'))],
    [P('↓', 'ArrowText')],
    [diagram_box('Save / rate / continue to a provider')],
], colWidths=[166*mm], hAlign='CENTER')
diagram.setStyle(TableStyle([
    ('ALIGN',(0,0),(-1,-1),'CENTER'),
    ('LEFTPADDING',(0,0),(-1,-1),0),
    ('RIGHTPADDING',(0,0),(-1,-1),0),
    ('TOPPADDING',(0,0),(-1,-1),1),
    ('BOTTOMPADDING',(0,0),(-1,-1),1),
]))
story += [diagram,Spacer(1,3*mm),
P('This flow is a proposed interpretation of documented behavior, not a claim that every provider result will always load. If a live provider fails or a key is unavailable, the interface should explain the limitation and distinguish any sample content from live results. The visitor must retain an easy way to back out, change filters, or choose another candidate. A random result should be drawn only from the visible, eligible set so that the action feels understandable and fair.', 'BodyX'),
PageBreak(),

P('9. Functional Feature Analysis','Section'),
P('<b>Homepage and navigation:</b> The home view presents the PICKO identity, search, guest/profile controls, seven category cards, a mood slider, Roll Combo, Choose/Roll mode, evening combo, group-roll controls, and a trending strip. Its function is to expose the breadth of the site without asking visitors to understand its data providers first. The homepage should label status clearly when featured content is live, sample, or unavailable.', 'BodyX'),
P('<b>Mood Picker:</b> The dedicated mood board offers five levels—Chill, Cozy, Balanced, Hype, and Thrill—and aligns category suggestions in a row. A user can roll the selected row, refresh all rows, save a combo, or start a group roll. Mood is stored locally and shared with the home slider. This is explicit preference input; it should not be described as emotion detection or psychological profiling.', 'BodyX'),
P('<b>Category discovery:</b> Shared category templates provide filters, recommendation cards, current picks, details, refresh/load-more behavior, and trending/classic content where available. Category filters reflect practical decision variables. A details panel can show ratings, counts, runtime, price, date, pages, creator, or other metadata only when a source supplies it. Missing fields are intentionally not fabricated.', 'BodyX'),
P('<b>Search and hand-off:</b> Search can query provider or cross-category results; item actions link outward to services such as JustWatch/IMDb, Spotify/YouTube Music, Steam and browser-game catalogues, YouTube, Open Library/Google Play Books, and event-discovery pages. PICKO does not play or host the media itself. <b>Watchlist and profile:</b> Saved picks and the local profile remain on that browser/device in the documented prototype. The login control is not a production authentication service. <b>Activity:</b> the local API can record aggregate category/title activity for trending, but public multi-user analytics require a deployed service with persistent storage.', 'BodyX'),
P('The feature inventory suggests a coherent product direction; availability and completeness still vary by category and configuration. This distinction should be visible in progress reporting and user-facing status messages.', 'BodyX'),
PageBreak(),

P('10. Seven Categories and Their Decision Variables','Section'),
P('A cross-category product cannot assume that one filter set fits every kind of entertainment. The table summarizes the intended categories from the handoff and README. It is a product taxonomy, not a claim that every filter is currently mapped to a complete live provider field.', 'BodyX')]
category_rows = [
    [P('<b>Category</b>','SmallX'),P('<b>Useful decision context</b>','SmallX'),P('<b>Representative detail / next step</b>','SmallX')],
    [P('Movies & series','SmallX'),P('Mood, genre, language, runtime, viewing company, service and age suitability.','SmallX'),P('Rating, runtime, cast or synopsis; legal search / provider link.','SmallX')],
    [P('Music','SmallX'),P('Mood, activity, genre, language, artist.','SmallX'),P('Artist, album, duration and music-service discovery.','SmallX')],
    [P('Games','SmallX'),P('Play style, genre, device, number of players and price.','SmallX'),P('Developer, platform, play time and store/browser-game link.','SmallX')],
    [P('Short videos','SmallX'),P('Mood, topic, language, creator and available minutes.','SmallX'),P('Creator and duration; YouTube search / Shorts feed.','SmallX')],
    [P('Podcasts','SmallX'),P('Topic, language, host, length and series format.','SmallX'),P('Host, episodes and audio discovery link.','SmallX')],
    [P('Books','SmallX'),P('Mood, genre, language, page range, author and format.','SmallX'),P('Author, summary, edition and legal book catalogue.','SmallX')],
    [P('Events','SmallX'),P('City, date, group, indoor/outdoor, event type and budget.','SmallX'),P('Venue, schedule, ticket details and local event page.','SmallX')],
]
category_table = Table(category_rows, colWidths=[31*mm,72*mm,60*mm], repeatRows=1, hAlign='LEFT')
category_table.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(-1,0),INK),('TEXTCOLOR',(0,0),(-1,0),colors.white),
    ('GRID',(0,0),(-1,-1),.35,HexColor('#cdd7e2')),('VALIGN',(0,0),(-1,-1),'TOP'),
    ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,HexColor('#f5f8fb')]),
    ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
    ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
]))
story += [category_table,Spacer(1,3*mm),
P('The matrix points to two design obligations. First, each filter must be translated into fields that a source actually supports; “mood,” for example, is not guaranteed to exist as a provider attribute. Second, relevance is contextual: budget, runtime, and group size can matter more than a generic rating in a given situation. Where a user asks for an attribute that is not available, PICKO should offer a transparent fallback rather than silently pretending to have filtered on it.', 'BodyX'),
PageBreak(),

P('11. User Experience, Accessibility, and Trust','Section'),
P('The interface uses a colorful identity, distinct category palettes, image-led cards, and a two-mode choice metaphor. The die makes randomization visible rather than hiding it inside an unexplained ranking. A consistent template helps visitors transfer what they learn from one category to another, while category-specific filters preserve meaningful differences. This design rationale is plausible, but only observational user testing can show whether labels such as “Roll,” “Pick by Vibe,” and “Trending” are understood as intended.', 'BodyX'),
P('Responsive design matters because the target tasks are short and may occur on a phone in a living room, during a commute, or while planning a local event. The responsive layout should preserve essential actions, not merely shrink cards. Filter access, selected-pick details, keyboard focus, touch targets, text contrast, and error messages need review at narrow widths. A mobile screen should retain a route to change the decision, inspect a source, and return from the provider hand-off.', 'BodyX'),
P('Accessibility should be evaluated against testable criteria such as WCAG 2.2: keyboard operation, visible focus, adequate contrast, text alternatives for meaningful images, labels and instructions for controls, and status messages that can be announced by assistive technology [17]. This report does not assert WCAG conformance; a manual and automated audit is future work. Color must not be the only indication of category or selection, and a mood slider should expose its current value in text.', 'BodyX'),
P('Trust depends on distinguishing a recommendation from an endorsement. Ratings need a named source and, when available, a count; popularity should not be presented as quality. Price and availability can change after the user leaves PICKO. Provider logos, images, and metadata have licensing and attribution terms. Clear wording such as “Open on provider” and “Availability may change” helps the visitor understand the hand-off and prevents the interface from implying that PICKO owns or verifies the destination content.', 'BodyX'),
PageBreak(),

P('12. Conceptual System Architecture and Deployment','Section'),
P('The project combines a browser interface with an optional lightweight Python service. HTML pages and CSS present the homepage, categories, mood board, and watchlist. JavaScript manages the user journey, local preferences, filters, render states, and provider-independent interactions. The Python server exposes discovery, search, details, provider status, aggregate tracking, and trending endpoints. Provider adapters request and normalize third-party data; environment variables hold optional credentials. A short in-memory cache helps reduce repeat requests.', 'BodyX')]
arch = Table([
    [diagram_box('Visitor browser<br/>Homepage · categories · mood board · watchlist')],
    [P('↕ Local preferences / watchlist stay on this device', 'ArrowText')],
    [diagram_box('PICKO local Python service<br/>Search · discovery · details · status · aggregate activity')],
    [P('↕ Provider adapters, cache, and region settings', 'ArrowText')],
    [diagram_box('External catalogues / feeds<br/>Apple · Steam · Open Library · TVmaze / Wikipedia · optional APIs')],
    [P('↔ Optional aggregate activity store', 'ArrowText')],
    [diagram_box('popularity.json<br/>Category/title counts on the configured server')],
], colWidths=[166*mm], hAlign='CENTER')
arch.setStyle(TableStyle([('ALIGN',(0,0),(-1,-1),'CENTER'),('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,0),(-1,-1),1),('BOTTOMPADDING',(0,0),(-1,-1),1)]))
story += [arch,Spacer(1,3*mm),
P('The README makes a crucial deployment distinction: running <i>python3 server.py</i> serves the web pages and enables the local API; opening the HTML directly or using a static-only host such as GitHub Pages does not run that API. Thus static hosting can deliver the front end but cannot provide live discovery or server-side aggregate activity by itself. A public deployment needs an appropriate Python host, persistent storage, environment-based secret management, monitoring, and an operational plan for provider limits. Local sign-in remains a device-local profile, not secure account authentication.', 'BodyX'),
PageBreak(),

P('13. Current Data Sources, Provenance, and Coverage','Section'),
P('PICKO has no single central catalogue. The current strategy is to obtain candidate metadata from category-specific external sources, normalize only the fields needed for display, and provide an outbound route. The README documents Apple chart/search feeds for music and podcasts; Steam search and top-selling data for games; Open Library for book discovery; TVmaze and Wikipedia for some series/film information; public YouTube Shorts feeds with an optional YouTube Data API key; and live event discovery links until Ticketmaster is configured. Optional TMDB, YouTube, and Ticketmaster credentials enable broader in-app coverage [19–24].', 'BodyX')]
source_rows = [
    [P('<b>Data stream</b>','SmallX'),P('<b>What it supports</b>','SmallX'),P('<b>Constraint to disclose</b>','SmallX')],
    [P('External catalog/feed','SmallX'),P('Candidates, metadata, artwork, chart/search results.','SmallX'),P('Provider terms, region, quotas, field gaps and freshness.','SmallX')],
    [P('Local seed examples','SmallX'),P('Fallback/demo content and interface initialization.','SmallX'),P('Not a live ranking; must be labelled as sample/static.','SmallX')],
    [P('Browser storage','SmallX'),P('Mood preference, local profile, saved picks/combos.','SmallX'),P('Device-local; does not synchronize across users/devices.','SmallX')],
    [P('popularity.json','SmallX'),P('Aggregate category/title activity on the local server.','SmallX'),P('Not user-level behavior or a trained preference dataset.','SmallX')],
]
source_table = Table(source_rows, colWidths=[37*mm,65*mm,61*mm], repeatRows=1, hAlign='LEFT')
source_table.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(-1,0),INK),('TEXTCOLOR',(0,0),(-1,0),colors.white),
    ('GRID',(0,0),(-1,-1),.35,HexColor('#cdd7e2')),('VALIGN',(0,0),(-1,-1),'TOP'),
    ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,HexColor('#f5f8fb')]),
    ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
    ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
]))
story += [source_table,Spacer(1,3*mm),
P('Source provenance should be visible enough to answer four questions: Where did this fact come from? When was it retrieved or updated? Is it a provider rank, an external rating, or a PICKO activity count? What does a missing value mean? In particular, a PICKO aggregate “trending” count must not be merged with a provider’s chart rank or view count. Metadata should be normalized without losing its source label or identifier, and caches should respect each provider’s documented rules. Open Library explicitly asks applications to make human-oriented requests, identify themselves, and cache responses; it warns against using the service as a bulk backend [20].', 'BodyX'),
PageBreak(),

P('14. Literature Review: Choice Overload and Decision Support','Section'),
P('The project’s rationale is often described informally as “too many choices.” Research requires a more precise account. Iyengar and Lepper’s experiments demonstrated that an extensive assortment can reduce engagement or purchase behavior in particular contexts [8], helping establish the choice-overload question. Later synthesis found that the average effect across studies is not reliably large and that outcomes vary considerably by context [9]. Chernev, Böckenholt, and Goodman’s review emphasizes moderators including assortment complexity, task difficulty, preference uncertainty, and decision goal [10]. Therefore, choice overload is not a universal law and should not be used as a blanket claim about every visitor or catalogue.', 'BodyX'),
P('For PICKO, the practical implication is that decision support must be adaptive to the task. A user who knows the desired genre and language may benefit from strong filters; a user who is unsure may prefer a small, varied shortlist. A visitor who wants a surprise may value the roll; another may see randomization as loss of control. The relevant comparison is not “many options are bad” but whether a particular decision aid helps a visitor reach a satisfactory option under a defined context.', 'BodyX'),
P('The website’s six-item shortlist, refresh control, mood slider, and Choose/Roll alternatives can be interpreted as design responses to uncertainty and effort. However, the supplied project documents contain no controlled evidence that six is optimal, that mood improves choices, or that rolling saves time. Those details should be treated as adjustable design hypotheses. A useful pilot would ask users to choose in realistic scenarios, compare both paths, and observe abandonment, time, perceived control, and satisfaction.', 'BodyX'),
P('This research also cautions against optimizing only for clicks. A click may mean curiosity, not satisfaction; saving may indicate future interest, not actual consumption. PICKO should define its outcome construct before collecting data—for example, “visitor reports a suitable choice” or “successfully opens a relevant destination”—and use behavioral measures as imperfect proxies. The literature supports the question the project asks, not a claim that the prototype has already solved it.', 'BodyX'),
PageBreak(),

P('15. Literature Review: Recommender System Approaches','Section'),
P('Classical recommender-system literature distinguishes several families [1, 4, 5]. <b>Content-based methods</b> use item properties and explicit or inferred user interests. They can support cold-start visitors if item metadata and user constraints exist, but they may over-specialize around already-known attributes and depend on metadata quality. PICKO’s genre, language, length, price, location, and mood filters fit this family when the selected fields are available.', 'BodyX'),
P('<b>Collaborative filtering</b> uses patterns in interactions across multiple users. It can identify relationships not evident from item descriptions, but requires sufficiently dense, well-governed interaction data and can struggle with new users/items or sparse data. The current aggregate counts in <i>popularity.json</i> are insufficient for collaborative filtering because they are not user-item preference histories and do not capture who liked what. A global count can order a small set by activity but cannot personalize it.', 'BodyX'),
P('<b>Knowledge- or constraint-based recommendation</b> maps explicit requirements to candidates, which is useful when requirements are clear and interaction history is unavailable. This matches the user-controlled filter path. <b>Hybrid methods</b> combine techniques or evidence sources to address limitations; the project’s integration of external provider feeds, explicit filters, sample seeds, and activity metrics is hybrid at the product/data level, but not yet a trained hybrid recommender [5].', 'BodyX'),
P('The appropriate near-term approach is a transparent candidate pipeline: retrieve candidates from a permitted provider, normalize source-backed metadata, exclude items that violate explicit constraints, then order remaining candidates using a simple explainable rule such as relevance, freshness, and diversity. Maintain the random roll as a separate user-selected mechanism. A later model should be introduced only when data and evaluation justify it; algorithmic complexity is not itself evidence of usefulness.', 'BodyX'),
P('This staged architecture also makes failures diagnosable. Candidate retrieval, metadata normalization, filtering, ranking, and selection are distinct steps; if no candidate appears, the visitor should know whether the cause was a provider, a filter combination, or an empty catalogue. This transparency improves reliability and research interpretability.', 'BodyX'),
PageBreak(),

P('16. Literature Review: Context, Mood, and Choice Control','Section'),
P('Context-aware recommendation research argues that relevance can depend on factors beyond a stable user profile—for example, time, place, activity, or social situation [11, 12]. PICKO’s filter design reflects this principle: runtime and viewing company can matter for screen content; device and player count for games; available minutes for short video; and city/date/budget for events. These are decision contexts, not necessarily enduring characteristics about a person.', 'BodyX'),
P('Mood is a more delicate feature. The mood slider and five-level board provide a simple way for a visitor to state a current preference. They do not measure the visitor’s emotion. A sound product should use neutral language (“choose a mood”) and allow a visitor to change or clear the setting. The interface should avoid psychological claims, sensitive inference, or retaining mood longer than needed. As a context cue, mood may help filter candidates, but its value varies by category and person and should be tested separately.', 'BodyX'),
P('The two modes also support autonomy. A visitor can express constraints and retain control, or explicitly delegate one decision to a random roll. The roll should not be confused with relevance scoring: it is a playful selection among candidates. A future option could let the visitor set a “surprise level” or lock non-negotiable constraints before rolling. This would preserve user agency while still reducing choice effort.', 'BodyX'),
P('The literature on human-centered recommender evaluation emphasizes that system outcomes and user experience are connected but distinct; perceived control, transparency, and satisfaction can affect how users judge recommendations [14]. For PICKO, useful questions include: Do people understand why an item was shown? Do they trust a provider rating? Can they recover from a poor roll? Does changing the mood slider visibly change the set? These are concrete interaction questions for usability testing, not assumptions that should be left to design intuition.', 'BodyX'),
PageBreak(),

P('17. Literature Review: Diversity, Explanations, and Group Choice','Section'),
P('A ranked list can be accurate yet monotonous. Work on topic diversification shows that recommendation lists can be made more varied, addressing the risk that relevance-only ranking repeatedly presents near-duplicates [7]. PICKO’s small shortlist should therefore be assessed for useful variety: genres, creators, formats, or categories should differ enough to offer genuine alternatives, while still respecting the user’s selected constraints. Diversity is not a reason to include irrelevant items; it is a secondary objective after eligibility and minimum relevance.', 'BodyX'),
P('Explanations can help visitors understand why a result appears: “matches your thriller mood and under-two-hour limit,” or “popular in your selected category.” These explanations are especially important when data sources provide different signals. The interface should distinguish a provider rating from a PICKO activity count, a provider chart position, a match to a chosen filter, and a random roll. The user-experience framework of Knijnenburg et al. highlights the need to examine the interaction between system properties, user perceptions, and behavioral outcomes [14].', 'BodyX'),
P('Group recommendation is not just individual recommendation multiplied by the number of people. Group systems must address how preferences are elicited, aggregated, and balanced—such as fairness to minority preferences, consensus, and the risk that a dominant member controls the outcome [13]. PICKO’s Group Roll invitation is a useful starting point for shared discovery, but the current repository does not establish a preference-voting or fairness mechanism. A future group flow could let each participant submit a short private preference, then show overlap and alternatives, with an explicit option for a random tie-break.', 'BodyX'),
P('A group feature should be evaluated separately from individual choice. Useful outcomes include whether everyone can participate, whether the result feels acceptable to each member, whether one person dominates, and how long the group needs to decide. These outcomes require participant-level consent and careful study design; recording named social preferences is not necessary for an initial usability pilot.', 'BodyX'),
PageBreak(),

P('18. Literature Review: Evaluation Beyond Accuracy','Section'),
P('Offline recommendation evaluation compares a model’s output with a held-out dataset, often using ranking or prediction metrics. Such experiments are useful for repeatable comparisons but depend on assumptions about how historical ratings reflect future exposure and preferences. Castells and Moffat describe important challenges and directions for offline recommender evaluation [10]. Bauer, Zangerle, and Said’s 2024 review maps current evaluation practices and perspectives, reinforcing that metrics, datasets, and study designs vary across recommender research [11]. These sources support careful method reporting rather than an automatic claim that one offline score represents product quality.', 'BodyX'),
P('For PICKO, evaluation has three levels. <b>Interaction quality:</b> Can a visitor understand the interface, apply filters, and recover from an unsuitable result? <b>Decision outcome:</b> Does the visitor complete a task, accept a pick, or report a satisfactory choice? <b>Recommendation properties:</b> Are candidates relevant, diverse, fresh, and sufficiently covered by the provider? These levels should be measured separately because a useful UI can exist before a learned ranking model, and a high metric can coexist with a frustrating experience.', 'BodyX'),
P('A small randomized or counterbalanced usability pilot can compare Choose and Roll using matched scenarios. For the live site, later controlled experiments must define a primary outcome in advance, check that provider results are comparable, and avoid interpreting a small number of saves as strong evidence. For an offline movie baseline, compare simple popularity and collaborative methods on a stable MovieLens release; report Precision@k or NDCG@k together with catalog coverage and diversity. No metric should be presented without dataset version, split design, baseline, and limitations.', 'BodyX'),
P('The current project has no documented evaluation results. The roadmap should therefore prioritize a baseline study before advanced modeling. A null result is useful: if visitors do not find rolling helpful, the product can improve controls or focus on better search rather than assuming that more machine learning is needed.', 'BodyX'),
PageBreak(),

P('19. Research Gap and PICKO Conceptual Framework','Section'),
P('The review yields a focused gap between the product idea and evidence. Choice-overload research shows that choice support is context-dependent [8–10]; recommender literature offers methods for using attributes, behavior, and context [1, 5, 11, 12]; user-experience research cautions that relevance metrics alone do not describe the experience [14]; and group recommendation adds social objectives beyond individual ranking [13]. Yet the supplied PICKO repository contains no user study showing that its cross-category Choose/Roll interface improves decisions.', 'BodyX'),
P('The project can be framed as a chain: (1) visitor situation and stated constraints; (2) eligible candidates and source-quality limits; (3) decision aid—filters, shortlist, explanation, or roll; (4) visitor response; and (5) independently measured outcomes. Provider quality and interface accessibility influence each stage. The relevant outcome is not merely “a title was clicked” but whether the visitor completed the choice task with acceptable effort and felt the result was suitable.', 'BodyX'),
P('A testable hypothesis is: <i>For visitors who are uncertain about what entertainment to choose, a small, varied shortlist with an explicit random option will reduce perceived decision effort relative to unstructured browsing, without materially reducing reported choice satisfaction.</i> This hypothesis is intentionally conditional. It may hold for some categories or contexts but not others. A second question is whether filters improve perceived control for visitors with clear preferences compared with roll-only discovery.', 'BodyX'),
P('The framework separates product functionality from research evidence. Existing files demonstrate features and integration pathways. A usability study can examine task experience. A benchmark can test a movie-ranking method. Only a responsibly deployed longitudinal study could address repeated use, personalization, and long-term retention. The report does not conflate these levels or attribute causal outcomes to the current prototype.', 'BodyX'),
PageBreak(),

P('20. Proposed Development Roadmap','Section'),
P('The roadmap extends the five-stage plan already present in the report. It sequences evidence and operational readiness before learned personalization. Durations are planning estimates, not commitments or measured completion dates.', 'BodyX')]
roadmap_rows = [
    [P('<b>Phase</b>','SmallX'),P('<b>Key work</b>','SmallX'),P('<b>Exit evidence</b>','SmallX')],
    [P('1. Baseline<br/>Weeks 1–2','SmallX'),P('Test all seven category journeys; classify live, sample, key-dependent, and outbound-only behavior. Document provider fields and errors.','SmallX'),P('Feature/provider matrix; repeatable smoke checklist.','SmallX')],
    [P('2. Trust & data<br/>Weeks 3–4','SmallX'),P('Clarify local vs server data, consent, retention, event labels, attribution, and deletion. Check cache/rate-limit behavior.','SmallX'),P('Data dictionary; user notice; data-flow review.','SmallX')],
    [P('3. Usability pilot<br/>Weeks 5–7','SmallX'),P('Observe participants doing matched Choose and Roll tasks. Measure task completion/time and perceived control/satisfaction.','SmallX'),P('Exploratory results, limitations, prioritized changes.','SmallX')],
    [P('4. Ranking trial<br/>Weeks 8–10','SmallX'),P('Use stable MovieLens for movie-only benchmark; compare baseline and explainable content/context scoring. Assess diversity and coverage.','SmallX'),P('Reproducible benchmark and model card.','SmallX')],
    [P('5. Controlled iteration<br/>Weeks 11–12','SmallX'),P('Deploy only after reliability/privacy review; compare revised experience to baseline with guardrail measures.','SmallX'),P('Evaluation report and keep/change/rollback decision.','SmallX')],
    [P('6. Expansion<br/>Later','SmallX'),P('Add category-specific data only when provider terms, coverage, budget, and user value are established. Consider group voting after individual flows work.','SmallX'),P('Provider readiness and new study plan per category.','SmallX')],
]
roadmap_table = Table(roadmap_rows, colWidths=[32*mm,93*mm,38*mm], repeatRows=1, hAlign='LEFT')
roadmap_table.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(-1,0),INK),('TEXTCOLOR',(0,0),(-1,0),colors.white),
    ('GRID',(0,0),(-1,-1),.35,HexColor('#cdd7e2')),('VALIGN',(0,0),(-1,-1),'TOP'),
    ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,HexColor('#f5f8fb')]),
    ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
    ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
]))
story += [roadmap_table,Spacer(1,3*mm),
P('At every phase, maintain a decision log: what changed, why it changed, what evidence supports it, what risks remain, and how the team would reverse the change. Do not add a provider integration simply to increase the number of logos. Prioritize a stable and accurate visitor experience in the categories users actually need.', 'BodyX'),
PageBreak(),

P('21. Proposed Dataset and Data Governance Plan','Section'),
P('There is no unified PICKO training dataset in the supplied project. Three different data types must remain conceptually separate. <b>Catalog data</b> comes from providers and describes candidate items. <b>Benchmark data</b> such as MovieLens contains historical movie ratings for research comparison. <b>Product-study events</b> are collected from consenting PICKO visitors to evaluate the interface. Combining these without a clear key, permission, and purpose would create a misleading or overreaching dataset.', 'BodyX'),
P('For the movie benchmark, MovieLens 32M is a stable option: 32,000,204 ratings, 2,000,072 tag applications, 87,585 movies, and 200,948 users; it covers ratings collected from 1995 to October 2023 [15, 16]. GroupLens states that use is for research purposes under its README terms, prohibits commercial/revenue-bearing use without permission, and requires acknowledgment. The dataset has no demographics and is movie-focused; it cannot represent PICKO’s seven categories or mood, city, and group decisions. The title “32M” is not a guarantee of current market representativeness.', 'BodyX')]
dataset_rows = [
    [P('<b>Record</b>','SmallX'),P('<b>Candidate fields</b>','SmallX'),P('<b>Purpose / safeguard</b>','SmallX')],
    [P('Catalog item','SmallX'),P('Category, provider ID, title, source, retrieval time, available metadata, URL.','SmallX'),P('Discovery only; respect provider license and retention rules.','SmallX')],
    [P('Study session','SmallX'),P('Random session token, consent state, study task ID, broad device class.','SmallX'),P('No name/email; expire after the study retention period.','SmallX')],
    [P('Interaction event','SmallX'),P('Category, item ID, view/select/save, mode, filter event, timestamp.','SmallX'),P('Log only events necessary to answer prespecified questions.','SmallX')],
    [P('Outcome response','SmallX'),P('Task complete, time band, simple ease/satisfaction rating.','SmallX'),P('Collect voluntarily; publish aggregates, not individual traces.','SmallX')],
]
dataset_table = Table(dataset_rows, colWidths=[32*mm,77*mm,54*mm], repeatRows=1, hAlign='LEFT')
dataset_table.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(-1,0),INK),('TEXTCOLOR',(0,0),(-1,0),colors.white),
    ('GRID',(0,0),(-1,-1),.35,HexColor('#cdd7e2')),('VALIGN',(0,0),(-1,-1),'TOP'),
    ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,HexColor('#f5f8fb')]),
    ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
    ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
]))
story += [dataset_table,Spacer(1,3*mm),
P('A small class or project usability study need not become a permanent product analytics system. Store study data separately from the live service, use a short retention period, and delete raw event data after analysis when feasible. Public trend counts should stay aggregate. A future recommender dataset should include explicit definitions for positive and negative feedback, exposure (what the visitor actually saw), time windows, missing events, and consent. Without exposure, a non-click cannot be interpreted as dislike.', 'BodyX'),
PageBreak(),

P('22. Risk, Ethics, and Limitations','Section'),
P('<b>Data and privacy:</b> The current local design minimizes central identity data, but deployment changes the risk. Browser storage can be lost or shared on a device; a server-side event service introduces access control, retention, and breach responsibilities. Before scaling activity collection, document what is logged, why, for how long, who can access it, and how deletion works. NIST’s Privacy Framework provides a voluntary risk-management structure; it is guidance, not a legal compliance certificate [18].', 'BodyX'),
P('<b>Provider and content risk:</b> APIs may change, be unavailable, restrict usage, or return incomplete regional results. Images and metadata may have separate terms. API keys must remain server-side and out of public repositories. A provider search link is not a guarantee of legal availability, price, or suitability. Continue the project rule against unlicensed content; show clear source/availability caveats and avoid claiming “free” without item-specific evidence.', 'BodyX'),
P('<b>Ranking and representation risk:</b> Provider charts can reproduce popularity bias, underrepresent local creators, or reflect platform-specific audiences. A global rating is not a neutral quality measure. Mood categories and genre labels can be culturally specific. A random roll is impartial only within its candidate pool; if retrieval is biased, the roll inherits that bias. Diversity, region coverage, accessibility, and user feedback should be reviewed across categories.', 'BodyX'),
P('<b>Research limitations:</b> The current project materials contain no participant data, no measured outcomes, no complete inventory of API coverage by region, and no trained personalized model. The report is based on repository documentation and current source inspection, with literature and official provider documentation used for context. External data coverage and terms can change. Research citations support the proposed rationale and evaluation—not a claim that PICKO has already reduced indecision or improved wellbeing.', 'BodyX'),
P('The appropriate response to these risks is staged validation, clear provenance, least-data collection, accessible interaction, and honest status labels. A trustworthy small discovery tool is more valuable than a broad but opaque recommender.', 'BodyX'),
PageBreak(),

P('23. Conclusion','Section'),
P('PICKO targets a recognizable product problem: people often have a leisure intention but lack a clear next choice, while discovery is spread across separate entertainment services and each activity has different constraints. The project responds with one multi-category entry point, seven entertainment areas, a mood board, explicit filters, a short candidate set, a playful roll, selected-item details, a watchlist, and provider hand-offs. The system’s central distinction is user agency: a visitor can narrow choices or deliberately delegate a selection.', 'BodyX'),
P('The literature supports studying this problem but urges caution. Choice overload is context-dependent rather than universal [8–10]. Recommender methods span content-based, collaborative, contextual, and hybrid approaches, each with different data needs [1, 4, 5, 11, 12]. Diversity, group fairness, explainability, and user experience should complement ranking accuracy [7, 13, 14]. The current prototype is a provider- and rule-driven discovery tool, not a trained cross-category personalization engine, and its effectiveness has not yet been empirically demonstrated.', 'BodyX'),
P('The recommended next step is not “add AI” by default. First establish a reliable baseline for each category, label live versus sample data, document privacy and provider constraints, and test the Choose and Roll flows with users. For offline ranking, use a stable, documented, movie-only benchmark such as MovieLens 32M under its terms; do not treat it as a dataset for all PICKO categories. For product learning, collect only consented, minimal study events and evaluate task completion, time, satisfaction, control, diversity, and operational reliability.', 'BodyX'),
P('PICKO has a clear and communicable purpose: helping visitors move from “What should I do?” to a relevant next step. Its progress should be judged by whether it makes that decision more understandable, inclusive, and satisfying—not by the number of categories or algorithms alone.', 'BodyX'),
PageBreak(),
P('References / Bibliography','Section'),
P('[1] F. Ricci, L. Rokach, and B. Shapira, “Introduction to Recommender Systems Handbook,” in <i>Recommender Systems Handbook</i>, 1st ed., Springer, 2011, pp. 1–35. DOI: <link href="https://doi.org/10.1007/978-0-387-85820-3_1" color="#0d8b82">10.1007/978-0-387-85820-3_1</link>.','Ref'),
P('[2] R. Burke, “Hybrid Recommender Systems: Survey and Experiments,” <i>User Modeling and User-Adapted Interaction</i>, vol. 12, pp. 331–370, 2002. DOI: <link href="https://doi.org/10.1023/A:1021240730564" color="#0d8b82">10.1023/A:1021240730564</link>.','Ref'),
P('[3] C. N. Ziegler, S. M. McNee, J. A. Konstan, and G. Lausen, “Improving Recommendation Lists Through Topic Diversification,” in <i>Proceedings of the 14th International Conference on World Wide Web</i>, 2005, pp. 22–32. DOI: <link href="https://doi.org/10.1145/1060745.1060754" color="#0d8b82">10.1145/1060745.1060754</link>.','Ref'),
P('[4] P. Castells and A. Moffat, “Offline recommender system evaluation: Challenges and new directions,” <i>AI Magazine</i>, vol. 43, no. 2, pp. 225–238, 2022. DOI: <link href="https://doi.org/10.1002/aaai.12051" color="#0d8b82">10.1002/aaai.12051</link>.','Ref'),
P('[5] C. Bauer, E. Zangerle, and A. Said, “Exploring the Landscape of Recommender Systems Evaluation: Practices and Perspectives,” <i>ACM Transactions on Recommender Systems</i>, 2024. DOI: <link href="https://doi.org/10.1145/3629170" color="#0d8b82">10.1145/3629170</link>.','Ref'),
P('[6] GroupLens Research, “MovieLens Datasets,” University of Minnesota. <link href="https://grouplens.org/datasets/movielens/" color="#0d8b82">https://grouplens.org/datasets/movielens/</link>. Accessed 17 December 2026.','Ref'),
P('[7] PICKO project source and handoff documentation: <i>README.md</i>, <i>index.html</i>, <i>data.js</i>, <i>providers.py</i>, and <i>server.py</i>, supplied website repository, reviewed 17 December 2026.','Ref'),
PageBreak(),
P('References / Bibliography (continued)','Section'),
P('[8] S. S. Iyengar and M. R. Lepper, “When Choice Is Demotivating: Can One Desire Too Much of a Good Thing?,” <i>Journal of Personality and Social Psychology</i>, vol. 79, no. 6, pp. 995–1006, 2000. DOI: <link href="https://doi.org/10.1037/0022-3514.79.6.995" color="#0d8b82">10.1037/0022-3514.79.6.995</link>.','Ref'),
P('[9] B. Scheibehenne, R. Greifeneder, and P. M. Todd, “Can There Ever Be Too Many Options? A Meta-Analytic Review of Choice Overload,” <i>Journal of Consumer Research</i>, vol. 37, no. 3, pp. 409–425, 2010. DOI: <link href="https://doi.org/10.1086/651235" color="#0d8b82">10.1086/651235</link>.','Ref'),
P('[10] A. Chernev, U. Böckenholt, and J. Goodman, “Choice overload: A conceptual review and meta-analysis,” <i>Journal of Consumer Psychology</i>, vol. 25, no. 2, pp. 333–358, 2015. DOI: <link href="https://doi.org/10.1016/j.jcps.2014.08.002" color="#0d8b82">10.1016/j.jcps.2014.08.002</link>.','Ref'),
P('[11] G. Adomavicius and A. Tuzhilin, “Toward the Next Generation of Recommender Systems: A Survey of the State-of-the-Art and Possible Extensions,” <i>IEEE Transactions on Knowledge and Data Engineering</i>, vol. 17, no. 6, pp. 734–749, 2005. DOI: <link href="https://doi.org/10.1109/TKDE.2005.99" color="#0d8b82">10.1109/TKDE.2005.99</link>.','Ref'),
P('[12] G. Adomavicius, R. Sankaranarayanan, S. Sen, and A. Tuzhilin, “Incorporating Contextual Information in Recommender Systems Using a Multidimensional Approach,” <i>ACM Transactions on Information Systems</i>, vol. 23, no. 1, pp. 103–145, 2005. DOI: <link href="https://doi.org/10.1145/1055709.1055714" color="#0d8b82">10.1145/1055709.1055714</link>.','Ref'),
P('[13] A. Jameson and B. Smyth, “Recommendation to Groups,” in <i>The Adaptive Web: Methods and Strategies of Web Personalization</i>, Springer, 2007, pp. 596–627. DOI: <link href="https://doi.org/10.1007/978-3-540-72079-9_20" color="#0d8b82">10.1007/978-3-540-72079-9_20</link>.','Ref'),
P('[14] B. P. Knijnenburg, M. C. Willemsen, Z. Gantner, H. Soncu, and C. Newell, “Explaining the User Experience of Recommender Systems,” <i>User Modeling and User-Adapted Interaction</i>, vol. 22, pp. 441–504, 2012. DOI: <link href="https://doi.org/10.1007/s11257-011-9118-4" color="#0d8b82">10.1007/s11257-011-9118-4</link>.','Ref'),
P('[15] F. M. Harper and J. A. Konstan, “The MovieLens Datasets: History and Context,” <i>ACM Transactions on Interactive Intelligent Systems</i>, vol. 5, no. 4, article 19, 2015. DOI: <link href="https://doi.org/10.1145/2827872" color="#0d8b82">10.1145/2827872</link>.','Ref'),
P('[16] GroupLens Research, “MovieLens 32M Dataset README,” University of Minnesota. <link href="https://files.grouplens.org/datasets/movielens/ml-32m-README.html" color="#0d8b82">https://files.grouplens.org/datasets/movielens/ml-32m-README.html</link>. Accessed 17 December 2026.','Ref'),
PageBreak(),
P('References / Bibliography (continued)','Section'),
P('[17] World Wide Web Consortium, “Web Content Accessibility Guidelines (WCAG) 2.2,” W3C Recommendation, 12 December 2024. <link href="https://www.w3.org/TR/WCAG22/" color="#0d8b82">https://www.w3.org/TR/WCAG22/</link>.','Ref'),
P('[18] National Institute of Standards and Technology, “NIST Privacy Framework: A Tool for Improving Privacy through Enterprise Risk Management,” Privacy Framework 1.1. DOI: <link href="https://doi.org/10.6028/NIST.CSWP.40" color="#0d8b82">10.6028/NIST.CSWP.40</link>.','Ref'),
P('[19] The Movie Database (TMDB), “Application Authentication.” <link href="https://developer.themoviedb.org/docs/authentication-application" color="#0d8b82">https://developer.themoviedb.org/docs/authentication-application</link>. Accessed 17 December 2026.','Ref'),
P('[20] Internet Archive / Open Library, “APIs: Web API usage guidelines and rate limits.” <link href="https://openlibrary.org/developers/api" color="#0d8b82">https://openlibrary.org/developers/api</link>. Accessed 17 December 2026.','Ref'),
P('[21] Google, “YouTube Data API Overview.” <link href="https://developers.google.com/youtube/v3/getting-started" color="#0d8b82">https://developers.google.com/youtube/v3/getting-started</link>. Accessed 17 December 2026.','Ref'),
P('[22] Ticketmaster, “Discovery API v2.” <link href="https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/" color="#0d8b82">https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/</link>. Accessed 17 December 2026.','Ref'),
P('[23] TVmaze, “TVmaze API Documentation.” <link href="https://www.tvmaze.com/api" color="#0d8b82">https://www.tvmaze.com/api</link>. Accessed 17 December 2026.','Ref'),
P('[24] Apple, “Apple Music Feed Generator.” <link href="https://rss.marketingtools.apple.com/" color="#0d8b82">https://rss.marketingtools.apple.com/</link>. Accessed 17 December 2026.','Ref'),
P('[25] Valve, “Steam Web API Overview.” <link href="https://partner.steamgames.com/doc/webapi_overview" color="#0d8b82">https://partner.steamgames.com/doc/webapi_overview</link>. Accessed 17 December 2026.','Ref'),
Spacer(1,3*mm),P('Report note: This progress report describes only the files supplied in the project folder and the research sources listed above. API availability and third-party data coverage can change over time.','SmallX')]

doc.build(story, onFirstPage=page, onLaterPages=page)
print(OUT)
