% =============================================================================
% matgraph.cls — Custom document class for the MatGraph educational platform
% =============================================================================
% Engine: LuaLaTeX (required)
% Author: MatGraph
% Description: Premium minimalist document class for high school mathematics
%              (Matura exam preparation). Modular — all styling lives here.
% =============================================================================

\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{matgraph}[2026/05/17 v0.1 MatGraph Educational Document Class]

% -----------------------------------------------------------------------------
% 1. ENGINE GUARD
%    This class requires LuaLaTeX for modern font loading via fontspec.
%    Fail early with a clear message rather than cryptic errors later.
% -----------------------------------------------------------------------------
\RequirePackage{iftex}
\ifluatex
  % Good — LuaLaTeX detected.
\else
  \ClassError{matgraph}{%
    This class requires LuaLaTeX.\MessageBreak
    Compile with: lualatex main.tex%
  }{Switch your engine to LuaLaTeX and recompile.}
\fi

% -----------------------------------------------------------------------------
% 2. CLASS OPTIONS
% -----------------------------------------------------------------------------

% Option: draft — enables draft mode (shows overfull boxes, disables images)
\newif\if@mgdraft
\@mgdraftfalse
\DeclareOption{draft}{\@mgdrafttrue\PassOptionsToClass{draft}{article}}

% Option: print — adjusts colours for black-and-white print output
\newif\if@mgprint
\@mgprintfalse
\DeclareOption{print}{\@mgprinttrue}

\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax

% -----------------------------------------------------------------------------
% 3. BASE CLASS
% -----------------------------------------------------------------------------
\LoadClass[a4paper, 11pt]{article}

% -----------------------------------------------------------------------------
% 4. PAGE GEOMETRY
% -----------------------------------------------------------------------------
\RequirePackage[
  a4paper,
  top=25mm,
  bottom=28mm,
  inner=28mm,
  outer=22mm,
  headsep=8mm,
  footskip=12mm,
  marginparwidth=18mm,
  marginparsep=4mm,
]{geometry}

% -----------------------------------------------------------------------------
% 5. UTILITY PACKAGES
% -----------------------------------------------------------------------------
\RequirePackage{etoolbox}       % \patchcmd, \apptocmd, robust hooks
\RequirePackage{xparse}         % \NewDocumentCommand
\RequirePackage{xcolor}         % Color definitions
\RequirePackage{graphicx}       % \includegraphics
\RequirePackage{calc}           % Length arithmetic

% -----------------------------------------------------------------------------
% 6. FONT ENGINE
% -----------------------------------------------------------------------------
\RequirePackage{fontspec}
\RequirePackage{unicode-math}

% -----------------------------------------------------------------------------
% 7. LANGUAGE & MICROTYPE
% -----------------------------------------------------------------------------
\RequirePackage{polyglossia}
\setdefaultlanguage{polish}
\setotherlanguage{english}

\RequirePackage{microtype}
\RequirePackage{ragged2e}
\RequirePackage{setspace}

% -----------------------------------------------------------------------------
% 8. MATH PACKAGES
% -----------------------------------------------------------------------------
\RequirePackage{amsmath}
% amssymb intentionally omitted — unicode-math provides a superset
\RequirePackage{mathtools}
% Strikethroughs for cancelling (skracanie): \cancel{x} slashes x. The standing preference
% (state/author-preferences.md) is to show cancelling this way; the strike uses the accent token.
\RequirePackage{cancel}
\renewcommand{\CancelColor}{\color{mgColorAccent}\thicklines}
% Student-notebook cancelling: the old number is struck and the number that replaces it is written
% small, centred above it (\mgcancelup, for a numerator) or below it (\mgcanceldown, for a
% denominator). Example: \dfrac{\mgcancelup{14}{2}}{\mgcanceldown{21}{3}}.
\newcommand{\mgcancelup}[2]{\ensuremath{\overset{\scriptstyle{\color{mgColorAccent}#2}}{\cancel{#1}}}}
\newcommand{\mgcanceldown}[2]{\ensuremath{\underset{\scriptstyle{\color{mgColorAccent}#2}}{\cancel{#1}}}}
% unicode-math has no \square (amssymb name); authors reach for it for "fill in the box".
\AtBeginDocument{\providecommand{\square}{\mdlgwhtsquare}}

% -----------------------------------------------------------------------------
% 9. LAYOUT & STRUCTURE
% -----------------------------------------------------------------------------
\RequirePackage{titlesec}       % Section heading styles  (Block 7)
\RequirePackage{fancyhdr}       % Headers and footers     (Block 8)
\RequirePackage{enumitem}       % List customisation

% -----------------------------------------------------------------------------
% 10. GRAPHICS & BOXES
% -----------------------------------------------------------------------------
\RequirePackage{tikz}
\RequirePackage{pgfplots}
\RequirePackage[most, breakable, skins]{tcolorbox}

\usetikzlibrary{calc, positioning, shapes.geometric, decorations.pathmorphing}

% -----------------------------------------------------------------------------
% 11. HYPERLINKS (loaded last to avoid conflicts)
% -----------------------------------------------------------------------------
\RequirePackage{hyperref}
\hypersetup{
  colorlinks  = true,
  linkcolor   = black,      % overridden in Block 3
  urlcolor    = black,
  citecolor   = black,
  pdfencoding = auto,
  pdfauthor   = {MatGraph},
}

% =============================================================================
% BLOCK 2 — TYPOGRAPHY & FONT STACK
% =============================================================================
%
%   Body text  → TeX Gyre Pagella  (Palatino-based humanist serif)
%   Math       → TeX Gyre Pagella Math  (matched pair)
%   Headings   → Inter / Inter Display  (geometric sans)
%   Monospace  → TeX Gyre Cursor
%
% Why Pagella over STIX Two: Pagella's wider letterforms read better at body
% size on screen. The Pagella/Inter pairing creates strong visual contrast
% without feeling jarring.

% -----------------------------------------------------------------------------
% 2.0  BUNDLED FONT LOCATION
%      Plus Jakarta Sans (OFL) ships next to the class in fonts/. kpathsea finds
%      next to matgraph.cls (found through TEXINPUTS), so no system install is needed.
% -----------------------------------------------------------------------------
\edef\mg@fontdir{\directlua{
  local f = kpse.find_file("matgraph.cls", "tex")
  if f then tex.sprint((f:gsub("[^/]+$", "")) .. "fonts/") end
}}

% -----------------------------------------------------------------------------
% 2.1  MAIN FONT   (neobrutalist theme: body text is Plus Jakarta Sans too)
% -----------------------------------------------------------------------------
\setmainfont{PlusJakartaSans-Regular.otf}[
  Path           = \mg@fontdir,
  Ligatures      = TeX,
  Numbers        = {Proportional, Lining},
  BoldFont       = PlusJakartaSans-Bold.otf,
  ItalicFont     = PlusJakartaSans-Italic.otf,
  BoldItalicFont = PlusJakartaSans-BoldItalic.otf,
  Scale          = 0.97,
]

% -----------------------------------------------------------------------------
% 2.2  SANS FONT
% -----------------------------------------------------------------------------
\setsansfont{PlusJakartaSans-Regular.otf}[
  Path           = \mg@fontdir,
  Ligatures      = TeX,
  Numbers        = {Proportional, Lining},
  Scale          = 0.97,
  BoldFont       = PlusJakartaSans-Bold.otf,
  ItalicFont     = PlusJakartaSans-Italic.otf,
  BoldItalicFont = PlusJakartaSans-BoldItalic.otf,
  FontFace       = {sb}{n}{PlusJakartaSans-SemiBold.otf},
  FontFace       = {sb}{it}{PlusJakartaSans-SemiBoldItalic.otf},
  FontFace       = {m}{n}{PlusJakartaSans-Medium.otf},
  FontFace       = {m}{it}{PlusJakartaSans-MediumItalic.otf},
]

\newcommand{\textsb}[1]{{\fontseries{sb}\sffamily #1}}
\newcommand{\textmed}[1]{{\fontseries{m}\sffamily #1}}

% Chapter title face: ExtraBold (name kept so \mgchapter is unchanged).
\newfontfamily\InterDisplay{PlusJakartaSans-ExtraBold.otf}[
  Path           = \mg@fontdir,
  Ligatures      = TeX,
  ItalicFont     = PlusJakartaSans-ExtraBoldItalic.otf,
  BoldFont       = PlusJakartaSans-ExtraBold.otf,
  BoldItalicFont = PlusJakartaSans-ExtraBoldItalic.otf,
  FontFace       = {sb}{n}{PlusJakartaSans-ExtraBold.otf},
  FontFace       = {sb}{it}{PlusJakartaSans-ExtraBoldItalic.otf},
]

% -----------------------------------------------------------------------------
% 2.3  MONOSPACE FONT
% -----------------------------------------------------------------------------
\setmonofont{TeX Gyre Cursor}[Scale = MatchLowercase]

% -----------------------------------------------------------------------------
% 2.4  MATH FONT
% -----------------------------------------------------------------------------
\setmathfont{TeX Gyre Pagella Math}

\newcommand{\liningfigures}[1]{{\addfontfeature{Numbers=Lining}#1}}

% -----------------------------------------------------------------------------
% 2.5  TYPOGRAPHIC SCALE
%      Minor-third scale (×1.200) rooted at 11pt body.
%      Change here to rescale globally.
% -----------------------------------------------------------------------------
\newlength{\mgFontSizeBody}       \setlength{\mgFontSizeBody}{11pt}
\newlength{\mgFontSizeSmall}      \setlength{\mgFontSizeSmall}{9.5pt}
\newlength{\mgFontSizeLabel}      \setlength{\mgFontSizeLabel}{8.5pt}
\newlength{\mgFontSizeSubsection} \setlength{\mgFontSizeSubsection}{12.5pt}
\newlength{\mgFontSizeSection}    \setlength{\mgFontSizeSection}{15pt}
\newlength{\mgFontSizeChapter}    \setlength{\mgFontSizeChapter}{26pt}

% -----------------------------------------------------------------------------
% 2.6  LINE SPACING & PARAGRAPH RHYTHM
% -----------------------------------------------------------------------------
\setstretch{1.18}

% No indent — parskip carries paragraph rhythm.
% Indent-based spacing conflicts with tcolorbox: first paragraph after a
% closed box would indent, breaking the flow.
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.5\baselineskip}

\setlist{
  topsep     = 4pt,
  itemsep    = 2pt,
  parsep     = 0pt,
  leftmargin = 1.8em,
}

% -----------------------------------------------------------------------------
% 2.7  MICROTYPE
% -----------------------------------------------------------------------------
\microtypesetup{
  protrusion = true,
  expansion  = true,
  tracking   = false,
}

% =============================================================================
% END OF BLOCK 2 — Typography
% =============================================================================

% =============================================================================
% BLOCK 3 — COLOR SYSTEM
% =============================================================================
%
% All colours are defined here as named tokens. Nothing in this class ever
% uses a raw hex value after this point — always a token name.
%
% Palette origin (brand):
%   #131515  #2b2c28  #339989  #7de2d1  #fffafb
%
% Expansion strategy:
%   - Brand neutrals → text hierarchy and surfaces
%   - Brand teal     → primary accent + tinted variants for backgrounds
%   - Semantic layer → one token per environment and per use case

% -----------------------------------------------------------------------------
% 3.1  NEOBRUTALIST PRIMITIVES
%      Mirrors the web app's CSS variables (--neo-*, --bg-*, --text-*).
%      Raw palette, referenced only within this block.
% -----------------------------------------------------------------------------
\definecolor{mg@black}   {HTML}{000000}   % --neo-black / --border-dark / --text-main
\definecolor{mg@charcoal}{HTML}{18181B}   % --text-subtle
\definecolor{mg@slate}   {HTML}{3F3F46}   % --text-muted
\definecolor{mg@dim}     {HTML}{71717A}   % --text-dim
\definecolor{mg@cream}   {HTML}{FBF7EE}   % --bg-main
\definecolor{mg@deep}    {HTML}{F3EFE2}   % --bg-deep
\definecolor{mg@white}   {HTML}{FFFFFF}   % --bg-card

\definecolor{mg@yellow}  {HTML}{FFE600}   % --neo-yellow
\definecolor{mg@green}   {HTML}{4ADE80}   % --neo-green
\definecolor{mg@blue}    {HTML}{38BDF8}   % --neo-blue
\definecolor{mg@pink}    {HTML}{FF70A6}   % --neo-pink
\definecolor{mg@purple}  {HTML}{C084FC}   % --neo-purple
\definecolor{mg@orange}  {HTML}{FB923C}   % --neo-orange

% Readable-on-cream variants for small coloured TEXT (pop colours are fills).
\definecolor{mg@pinkInk} {HTML}{D6246E}

% -----------------------------------------------------------------------------
% 3.2  SEMANTIC TEXT TOKENS
% -----------------------------------------------------------------------------
\colorlet{mgColorTextPrimary}   {mg@black}
\colorlet{mgColorTextSecondary} {mg@charcoal}
\colorlet{mgColorTextMuted}     {mg@slate}
\colorlet{mgColorTextAccent}    {mg@pinkInk}

\AtBeginDocument{\color{mgColorTextPrimary}}

% -----------------------------------------------------------------------------
% 3.3  SURFACE & LAYOUT TOKENS
% -----------------------------------------------------------------------------
\colorlet{mgColorPageBg}        {mg@cream}
\colorlet{mgColorRule}          {mg@black}
\colorlet{mgColorBorderSubtle}  {mg@black!25}
\colorlet{mgColorCard}          {mg@white}
\colorlet{mgColorShadow}        {mg@black}

\pagecolor{mgColorPageBg}

% -----------------------------------------------------------------------------
% 3.4  ACCENT TOKENS
% -----------------------------------------------------------------------------
\colorlet{mgColorAccent}        {mg@pinkInk}
\colorlet{mgColorAccentLight}   {mg@pink}
\colorlet{mgColorAccentFill}    {mg@yellow!45}

% -----------------------------------------------------------------------------
% 3.5  ENVIRONMENT COLOR TOKENS
%      Each tcolorbox environment uses exactly these tokens.
%      Naming: mgColor<Env><Role>
%        Border  — frame colour (always black in this theme)
%        Header  — header band fill (the pop colour)
%        Fill    — content area background
%        Title   — title text colour (inside header band)
% -----------------------------------------------------------------------------

% DEFINITION — blue
\colorlet{mgColorDefBorder}  {mg@black}
\colorlet{mgColorDefHeader}  {mg@blue}
\colorlet{mgColorDefFill}    {mg@white}
\colorlet{mgColorDefTitle}   {mg@black}

% THEOREM — yellow
\colorlet{mgColorThmBorder}  {mg@black}
\colorlet{mgColorThmHeader}  {mg@yellow}
\colorlet{mgColorThmFill}    {mg@white}
\colorlet{mgColorThmTitle}   {mg@black}

% PROOF — cream, dashed feel (reasoning, not declaration)
\colorlet{mgColorProofBorder} {mg@black}
\colorlet{mgColorProofFill}   {mg@cream}
\colorlet{mgColorProofText}   {mg@charcoal}

% TIP — green
\colorlet{mgColorTipBorder}  {mg@black}
\colorlet{mgColorTipHeader}  {mg@green}
\colorlet{mgColorTipFill}    {mg@white}
\colorlet{mgColorTipTitle}   {mg@black}

% METHOD — purple (a recipe the student follows)
\colorlet{mgColorMethod}      {mg@purple}
\colorlet{mgColorMethodFill}  {mg@white}

% PROBLEM — orange tag on a white card (exam feel)
\colorlet{mgColorProbBorder} {mg@black}
\colorlet{mgColorProbHeader} {mg@orange}
\colorlet{mgColorProbFill}   {mg@white}
\colorlet{mgColorProbTitle}  {mg@black}

% SOLUTION — separator inside problem
\colorlet{mgColorSolRule}    {mg@black}
\colorlet{mgColorSolText}    {mg@charcoal}

% PLOT — white card (the graph is the hero)
\colorlet{mgColorPlotBorder} {mg@black}
\colorlet{mgColorPlotFill}   {mg@white}

% -----------------------------------------------------------------------------
% 3.6  PLOT CURVE TOKENS
%      Three named curve colours. Change here, never in Block 5 styles.
%      Distinguishable without colour: solid / dashed / dotted.
% -----------------------------------------------------------------------------
\colorlet{mgColorPlot1}  {mg@pinkInk}    % Primary curve   — solid
\colorlet{mgColorPlot2}  {mg@black}      % Secondary curve — dashed
\colorlet{mgColorPlot3}  {mg@slate}      % Tertiary curve  — dotted

% -----------------------------------------------------------------------------
% 3.7  HYPERLINK COLOURS
% -----------------------------------------------------------------------------
\hypersetup{
  linkcolor  = mgColorAccent,
  urlcolor   = mgColorAccent,
  citecolor  = mgColorTextMuted,
}

% =============================================================================
% END OF BLOCK 3 — Color System
% =============================================================================

% =============================================================================
% BLOCK 4 — TCOLORBOX ENVIRONMENTS
% =============================================================================
%
% Environments:
%   definition  — formal math definition      (blue header, black frame, hard shadow)
%   theorem     — theorem / lemma             (yellow header, black frame, hard shadow)
%   proof       — proof block                 (cream, thin black frame, no shadow, QED)
%   tip         — study hint / mnemonic       (green header, black frame, hard shadow)
%   method      — how-to recipe               (purple METODA tag, numbered step badges)
%   problem     — exam-style problem          (orange header + nested solution)
%   plot        — figure / diagram card       (white card, black frame, hard shadow)
%
% All content environments share mg/base. plot has its own base.
% Colors are always consumed from Block 3 tokens.

% -----------------------------------------------------------------------------
% 4.00 PAGE-BREAK POLICY  (docs/pdf-standards.md § Page breaks)
%      No widows/orphans; short boxes (definition, theorem, tip, plot) never
%      split; a problem starts on a new page unless a useful part of it fits;
%      every box that does split logs an MGBREAK line that Tier-2 QA reads
%      (src/mathpdf/qa/pagebreaks.py).
% -----------------------------------------------------------------------------
\widowpenalty        = 10000
\clubpenalty         = 10000
\displaywidowpenalty = 10000

% \mg@needspace{<len>}: page break unless <len> of space is left on the page.
% Skipped right after a heading (\if@nobreak), so a heading is never stranded.
\newcommand{\mg@needspace}[1]{%
  \par
  \if@nobreak\else
    \begingroup
      \dimen@ = #1\relax
      \dimen@ii = \pagegoal
      \advance\dimen@ii -\pagetotal
      \ifdim\dimen@ > \dimen@ii
        \ifdim\dimen@ii > \z@ \vfil\fi
        \penalty-\@M
      \fi
    \endgroup
  \fi
}

% Headings keep with what follows: a section/subsection heading starts a page unless
% \mg@headspace of room is left (heading + two lines of text). Logged for Tier-2 QA:
%   MGHEAD kind=<section|subsection> page=<p> left=<room in pt> moved=<0|1>
\newlength{\mg@headspace}
\setlength{\mg@headspace}{220pt}   % spacing before + heading + after + lead-in + first box
\newcommand{\mg@headguard}[1]{%
  \par
  \if@nobreak\else
    \begingroup
      \dimen@ = \mg@headspace\relax
      \dimen@ii = \pagegoal
      \advance\dimen@ii -\pagetotal
      \ifdim\dimen@ > \dimen@ii
        \typeout{MGHEAD kind=#1 page=\thepage\space left=\the\dimen@ii\space moved=1}%
        \ifdim\dimen@ii > \z@ \vfil\fi
        \penalty-\@M
      \else
        \typeout{MGHEAD kind=#1 page=\thepage\space left=\the\dimen@ii\space moved=0}%
      \fi
    \endgroup
  \fi
}

% Logged once per split box: environment, page of the first part, its height.
\newcommand{\mg@breakmark}[1]{%
  \pgfpointdiff{\pgfpointanchor{frame}{south}}{\pgfpointanchor{frame}{north}}%
  \typeout{MGBREAK env=#1 page=\thepage\space first=\the\pgf@y}%
}
\tcbset{
  mg/breakmark/.style={overlay first={\mg@breakmark{#1}}},
}

% -----------------------------------------------------------------------------
% 4.0  SHARED BASE STYLE
% -----------------------------------------------------------------------------
% Neobrutalist primitives: --neo-border-width and --neo-shadow (hard, no blur).
\newlength{\mgBorderWidth}  \setlength{\mgBorderWidth}{1.6pt}
\newlength{\mgShadowOffset} \setlength{\mgShadowOffset}{4pt}
\tcbset{
  mg/shadow/.style={
    drop shadow = {xshift=\mgShadowOffset, yshift=-\mgShadowOffset,
                   fill=mgColorShadow, opacity=1},
  },
}

\tcbset{
  mg/base/.style={
    enhanced,
    breakable,
    arc          = 3pt,
    outer arc    = 3pt,
    boxrule      = \mgBorderWidth,
    titlerule    = \mgBorderWidth,
    mg/shadow,
    left         = 12pt,
    right        = 12pt,
    top          = 8pt,
    bottom       = 8pt,
    toptitle     = 5pt,
    bottomtitle  = 5pt,
    before skip  = 10pt plus 2pt minus 6pt,  % shrink lets a box fit instead of moving
    after skip   = 14pt plus 2pt minus 4pt,   % room for the hard shadow
    fonttitle    = {\sffamily\bfseries\fontsize{8pt}{10pt}\selectfont},
  },
}

% Header line: SPACED LABEL + optional user title
\newcommand{\mgBoxTitle}[2]{%
  \addfontfeature{LetterSpace=8}#1%
  \ifblank{#2}{}%
    {\addfontfeature{LetterSpace=0}\enspace\normalfont\mdseries\small\textbar\enspace #2}%
}

% -----------------------------------------------------------------------------
% 4.1  DEFINITION
% -----------------------------------------------------------------------------
\tcbset{
  mg/definition/.style={
    mg/base,
    unbreakable,
    mg/breakmark = definition,
    colback      = mgColorDefFill,
    colframe     = mgColorDefBorder,
    colbacktitle = mgColorDefHeader,
    coltitle     = mgColorDefTitle,
  },
}

\NewDocumentEnvironment{definition}{O{}}
  {\begin{tcolorbox}[mg/definition, title={\mgBoxTitle{DEFINICJA}{#1}}]}
  {\end{tcolorbox}}

% -----------------------------------------------------------------------------
% 4.2  THEOREM
% -----------------------------------------------------------------------------
\tcbset{
  mg/theorem/.style={
    mg/base,
    unbreakable,
    mg/breakmark = theorem,
    colback      = mgColorThmFill,
    colframe     = mgColorThmBorder,
    colbacktitle = mgColorThmHeader,
    coltitle     = mgColorThmTitle,
  },
}

\NewDocumentEnvironment{theorem}{O{}}
  {\begin{tcolorbox}[mg/theorem, title={\mgBoxTitle{TWIERDZENIE}{#1}}]}
  {\end{tcolorbox}}

% -----------------------------------------------------------------------------
% 4.3  PROOF
%      No header. Italic "Dowód." opener, right-aligned QED closer.
% -----------------------------------------------------------------------------
\tcbset{
  mg/proof/.style={
    mg/base,
    mg/breakmark    = proof,
    colback         = mgColorProofFill,
    colframe        = mgColorProofBorder,
    boxrule         = 1pt,
    no shadow,
    top             = 6pt,
    bottom          = 6pt,
    before upper    = {\color{mgColorProofText}\textit{Dowód.}\enspace},
  },
}

\newcommand{\mgQED}{%
  \hfill{\color{mgColorProofBorder}\rule{0.5em}{0.5em}}%
}

\@ifundefined{proof}
  {\NewDocumentEnvironment{proof}{}
     {\mg@needspace{4\baselineskip}\begin{tcolorbox}[mg/proof]}
     {\mgQED\end{tcolorbox}}}
  {\RenewDocumentEnvironment{proof}{}
     {\mg@needspace{4\baselineskip}\begin{tcolorbox}[mg/proof]}
     {\mgQED\end{tcolorbox}}}

% -----------------------------------------------------------------------------
% 4.4  TIP
% -----------------------------------------------------------------------------
\tcbset{
  mg/tip/.style={
    mg/base,
    unbreakable,
    mg/breakmark = tip,
    colback      = mgColorTipFill,
    colframe     = mgColorTipBorder,
    colbacktitle = mgColorTipHeader,
    coltitle     = mgColorTipTitle,
  },
}

\NewDocumentEnvironment{tip}{O{}}
  {\begin{tcolorbox}[mg/tip, title={\mgBoxTitle{WSKAZÓWKA}{#1}}]}
  {\end{tcolorbox}}

% -----------------------------------------------------------------------------
% 4.4b METHOD
%      A rounded indigo card with a METODA pill on its top edge: the recipe a
%      student follows. Optional argument = a bold title line. An `enumerate`
%      inside the box gets round numbered step badges (\mgstepbadge).
%      Short, so it never splits across pages (like definition/theorem/tip).
% -----------------------------------------------------------------------------
\newcommand{\mgstepbadge}[1]{%
  \tcbox[on line, enhanced, arc=1.6mm, outer arc=1.6mm,
          colback=mgColorMethod, colframe=mg@black, boxrule=1pt, boxsep=0pt,
          left=1.3mm, right=1.3mm, top=0.55mm, bottom=0.55mm, nobeforeafter]%
         {\sffamily\scriptsize\bfseries\color{mg@black}#1}%
}

\tcbset{
  mg/method/.style={
    enhanced,
    unbreakable,
    arc          = 3pt,
    outer arc    = 3pt,
    colback      = mgColorMethodFill,
    colframe     = mg@black,
    boxrule      = \mgBorderWidth,
    mg/shadow,
    left         = 12pt,
    right        = 12pt,
    top          = 14pt,
    bottom       = 9pt,
    before skip  = 18pt plus 2pt minus 6pt,  % room for the pill on the top edge
    after skip   = 14pt plus 2pt minus 4pt,   % room for the hard shadow
    overlay      = {\node[anchor=west, fill=mgColorMethod, draw=mg@black, line width=\mgBorderWidth,
                          text=mg@black, inner xsep=9pt, inner ysep=3pt,
                          font=\sffamily\bfseries\fontsize{8pt}{10pt}\selectfont]
                     at ([xshift=12pt]frame.north west) {\addfontfeature{LetterSpace=8}METODA};},
  },
}

\NewDocumentEnvironment{method}{O{}}
  {\begin{tcolorbox}[mg/method]%
   \setlist[enumerate,1]{label=\mgstepbadge{\arabic*}, leftmargin=2.2em, itemsep=3pt, topsep=4pt}%
   \ifblank{#1}{}{\textbf{#1}\par\vspace{2pt}}}
  {\end{tcolorbox}}

% -----------------------------------------------------------------------------
% 4.5  PROBLEM + SOLUTION
%      Full perimeter frame signals "task to complete".
%      Solution is nested inside problem, introduced by a ruled separator.
% -----------------------------------------------------------------------------
\tcbset{
  mg/problem/.style={
    mg/base,
    mg/breakmark = problem,
    colback      = mgColorProbFill,
    colframe     = mgColorProbBorder,
    colbacktitle = mgColorProbHeader,
    coltitle     = mgColorProbTitle,
  },
}

% The body is measured first: a problem up to half a page tall is never split (it
% moves to the next page whole); a longer one may split, but only after at least
% ~10 lines on the first page and never right after the solution header.
\newbox\mg@probbox
\NewDocumentEnvironment{problem}{O{Poziom podstawowy} +b}
  {%
    \mg@inproblemtrue
    \setbox\mg@probbox=\vbox{%
      \begin{tcolorbox}[mg/problem, unbreakable, title={\mgBoxTitle{ZADANIE}{#1}}]#2\end{tcolorbox}}%
    \dimen@=\ht\mg@probbox
    \advance\dimen@ \dp\mg@probbox
    \ifdim\dimen@ < .5\textheight   % unbreakable: TeX moves it whole if it does not fit
      \begin{tcolorbox}[mg/problem, unbreakable, title={\mgBoxTitle{ZADANIE}{#1}}]#2\end{tcolorbox}%
    \else
      \mg@needspace{10\baselineskip}%
      \begin{tcolorbox}[mg/problem, title={\mgBoxTitle{ZADANIE}{#1}}]#2\end{tcolorbox}%
    \fi
  }
  {}

\NewDocumentEnvironment{solution}{}
{%
  % The colour is set first: a colour whatsit after the \nobreak glue below would
  % be a legal break point. Rule + header + the first lines of the solution stay
  % together; the box may still split before the rule (statement | solution).
  \par\color{mgColorSolText}\vspace{8pt}%
  \noindent\textcolor{mgColorSolRule}{\rule{\linewidth}{1pt}}%
  \par\nobreak\vspace{5pt}%
  \noindent{%
    \sffamily\bfseries\fontsize{8pt}{10pt}\selectfont
    \addfontfeature{LetterSpace=6}%
    \color{mgColorTextPrimary}ROZWIĄZANIE%
  }\par\nobreak\vspace{5pt}%
}
{\par}

% -----------------------------------------------------------------------------
% 4.6  PLOT
%      Neutral card wrapping any figure (PGFPlots or TikZ geometry).
%      No header — the visual content speaks for itself.
%      Optional argument is a caption in muted sans below the content.
% -----------------------------------------------------------------------------
\tcbset{
  mg/plot/.style={
    enhanced,
    unbreakable,      % a figure never splits
    mg/breakmark = plot,
    arc          = 3pt,
    outer arc    = 3pt,
    boxrule      = \mgBorderWidth,
    mg/shadow,
    colframe     = mgColorPlotBorder,
    colback      = mgColorPlotFill,
    left         = 14pt,
    right        = 14pt,
    top          = 12pt,
    bottom       = 10pt,
    halign       = center,
    before skip balanced = 12pt,
    after skip balanced  = 12pt,
  },
}

% Inside a problem the problem card already frames the figure: no second frame, no shadow.
\newif\ifmg@inproblem
\tcbset{
  mg/plot inline/.style={
    mg/plot,
    boxrule      = 0pt,
    frame hidden,
    no shadow,
    colback      = mgColorProbFill,
    left         = 0pt,
    right        = 0pt,
    top          = 4pt,
    bottom       = 2pt,
  },
}

\NewDocumentEnvironment{plot}{O{}}
  {\par\ifdim\lastskip>\z@\else\nobreak\fi % the line that introduces a figure stays on its page
   % (not after another box: a penalty there would stop its skip from merging with ours)
   \ifmg@inproblem\begin{tcolorbox}[mg/plot inline]\else\begin{tcolorbox}[mg/plot]\fi}
  {%
    \ifblank{#1}{}{%
      \par\vspace{6pt}%
      {\centering
       \sffamily\fontsize{\mgFontSizeLabel}{11pt}\selectfont
       \color{mgColorTextMuted}#1\par}%
    }%
    \end{tcolorbox}%
  }

% =============================================================================
% END OF BLOCK 4 — tcolorbox Environments
% =============================================================================

% =============================================================================
% BLOCKS 5-6b — DIAGRAM / COMPONENT LIBRARY  (moved to matgraph-diagrams.sty)
% =============================================================================
%
% The function-plot, geometry, and number-line layers now live in a separate,
% independently-growing package, loaded here AFTER the graphics packages
% (Block 10) and the Block 3 colour tokens — so it sees exactly the environment
% it did when it lived inline. See docs/diagram-library.md.

\RequirePackage{matgraph-diagrams}

% =============================================================================
% BLOCK 7 — SECTION & CHAPTER HEADINGS
% =============================================================================
%
%   \mgchapter{Title}  — full-width TikZ band (not LaTeX \chapter)
%   \section           — Inter SemiBold + teal underrule
%   \subsection        — Inter Medium, teal square marker
%   \subsubsection     — muted italic, minimal
%
% \mgchapter is a purely visual device — it does not interact with LaTeX's
% chapter counter. This keeps the class on the simpler article base.

% -----------------------------------------------------------------------------
% 7.1  \section
% -----------------------------------------------------------------------------
\titleformat{\section}
  {\sffamily\fontseries{sb}\selectfont
   \fontsize{\mgFontSizeSection}{\mgFontSizeSection}\selectfont
   \color{mgColorTextPrimary}}
  {\color{mgColorAccent}\thesection\enspace}
  {0pt}
  {}
  [\vspace{3pt}{\color{mgColorRule}\titlerule[\mgBorderWidth]}]

\titlespacing*{\section}{0pt}{24pt}{12pt}

% -----------------------------------------------------------------------------
% 7.2  \subsection
% -----------------------------------------------------------------------------
\newcommand{\mgSubsecMarker}{%
  \raisebox{0.15ex}{%
    \textcolor{mgColorAccent}{\rule{0.42em}{0.42em}}%
  }\enspace
}

% The marker is the before-title code, not the label: subsections are unnumbered
% (Block 9.2), and titlesec drops the label of an unnumbered heading, so a label-borne marker
% never printed and the heading read as body text.
\titleformat{\subsection}
  {\sffamily\fontseries{sb}\selectfont
   \fontsize{\mgFontSizeSubsection}{\mgFontSizeSubsection}\selectfont
   \color{mgColorTextPrimary}}
  {}
  {0pt}
  {\mgSubsecMarker}

\titlespacing*{\subsection}{0pt}{16pt}{6pt}

% Keep every heading with the text after it (see \mg@headguard, Block 4.00).
\pretocmd{\section}{\mg@headguard{section}}{}{\PackageWarning{matgraph}{cannot patch \string\section}}
\pretocmd{\subsection}{\mg@headguard{subsection}}{}{\PackageWarning{matgraph}{cannot patch \string\subsection}}

% -----------------------------------------------------------------------------
% 7.3  \subsubsection
% -----------------------------------------------------------------------------
\titleformat{\subsubsection}
  {\sffamily\selectfont
   \fontsize{11pt}{13pt}\selectfont
   \color{mgColorTextMuted}\itshape}
  {}
  {0pt}
  {}

\titlespacing*{\subsubsection}{0pt}{10pt}{4pt}

% -----------------------------------------------------------------------------
% 7.4  \mgchapter{Title}
%      Full-width flat yellow slab: black frame, hard shadow, ExtraBold title,
%      three pop-colour squares on the right.
% -----------------------------------------------------------------------------
\newlength{\mg@bandHeight}
\setlength{\mg@bandHeight}{3.0cm}
% Long titles wrap (the text column stops short of the rings) and the band grows to fit;
% short titles keep the minimum \mg@bandHeight.
\newlength{\mg@bandH}
\newsavebox{\mg@chapterBox}

\newcommand{\mgchapter}[1]{%
  \clearpage
  \thispagestyle{plain}%
  \sbox{\mg@chapterBox}{\parbox{\dimexpr\linewidth-3.6cm\relax}{%
    \raggedright\color{mg@black}%
    \InterDisplay\fontseries{sb}\selectfont
    \fontsize{\mgFontSizeChapter}{32pt}\selectfont
    #1}}%
  \setlength{\mg@bandH}{\dimexpr\ht\mg@chapterBox+\dp\mg@chapterBox+1.4cm\relax}%
  \ifdim\mg@bandH<\mg@bandHeight\setlength{\mg@bandH}{\mg@bandHeight}\fi
  \noindent%
  \begin{tikzpicture}
    % Hard shadow, then the flat slab with a black frame (neo-box-lg).
    % The frame is drawn half a rule inside, so the picture is exactly \linewidth wide.
    \fill[mgColorShadow] (\mgShadowOffset, 0)
      rectangle (\linewidth, \mg@bandH - \mgShadowOffset);
    \draw[mg@black, line width=\mgBorderWidth, fill=mgColorThmHeader]
      (0.5\mgBorderWidth, \mgShadowOffset + 0.5\mgBorderWidth)
      rectangle (\linewidth - \mgShadowOffset - 0.5\mgBorderWidth, \mg@bandH - 0.5\mgBorderWidth);
    % Three pop squares, like the web app's badges.
    \foreach \i/\col in {0/mg@pink, 1/mg@green, 2/mg@blue} {
      \draw[mg@black, line width=\mgBorderWidth, fill=\col]
        (\linewidth - 3.2cm + \i*0.9cm, \mg@bandH / 2 - 0.3cm) rectangle +(0.6cm, 0.6cm);
    }

    \node[anchor=west, inner sep=0] at (0.55cm, \mg@bandH / 2) {\usebox{\mg@chapterBox}};
  \end{tikzpicture}%
  \vspace{14pt}\par%
}

% =============================================================================
% END OF BLOCK 7 — Section & Chapter Headings
% =============================================================================

% =============================================================================
% BLOCK 8 — HEADERS & FOOTERS
% =============================================================================

% Currently empty — screen PDF only, clean output.
\pagestyle{empty}
\fancypagestyle{plain}{\pagestyle{empty}}

% =============================================================================
% END OF BLOCK 8 — Headers & Footers
% =============================================================================

% =============================================================================
% BLOCK 9 — FINAL POLISH
% =============================================================================

% 9.1  Disable \maketitle — \mgchapter replaces the title concept entirely.
\renewcommand{\maketitle}{}

% 9.2  Section numbering depth — \section numbered, \subsection not.
\setcounter{secnumdepth}{1}

% 9.3  tcolorbox spacing — prevent \parskip from accumulating with box skips.
\tcbset{
  before skip balanced = 10pt,
  after skip balanced  = 10pt,
}

% 9.4  PDF metadata — authors override via \hypersetup{} in their .tex file.
\hypersetup{
  pdftitle  = {MatGraph — Materiały edukacyjne},
  pdfauthor = {MatGraph},
}

% 9.5  Math display spacing — tighten slightly for box-heavy worksheet layout.
\AtBeginDocument{%
  \abovedisplayskip      = 8pt plus 2pt minus 2pt%
  \belowdisplayskip      = 8pt plus 2pt minus 2pt%
  \abovedisplayshortskip = 4pt plus 2pt%
  \belowdisplayshortskip = 6pt plus 2pt minus 2pt%
}

% =============================================================================
% END OF BLOCK 9 — Final Polish
% =============================================================================
