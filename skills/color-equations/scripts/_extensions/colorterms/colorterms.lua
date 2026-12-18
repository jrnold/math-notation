--[[
colorterms: color-coded equation terms for Quarto and Pandoc.

Front matter:
  colorterms:
    energy: {color: blue, label: "energy at frequency $k$"}
    signal: {color: "#C24E00", dark: "#F28A4B", label: "the signal"}
  colorterms-mode: auto   # auto | color | monochrome

Math:    $\term{energy}{X_k} = \sum_n \term{signal}{x_n} \ldots$
Prose:   the [energy]{term=energy} at frequency $k$
Legend:  ::: colorterms-legend
         :::

Output by format:
  HTML + MathJax  \class{term-key}{...} styled by CSS, with a dark-mode color under body.quarto-dark
                  and the label as a hover tip (plain text: math in a label shows as its text);
                  prose spans get class term-key and a title
  HTML + KaTeX    {\color{#hex}...} (KaTeX drops \class unless trusted); light color only
  HTML, other     math uncolored (MathML, webtex, plain math: no \color); prose colored by CSS
  LaTeX / PDF     \definecolor{term-key} in the header; \term and \termtext macros
  Typst           colored prose; math left uncolored (Typst math has no \color)
  Markdown        {\color{#hex}...} in math for the renderer (MathJax, KaTeX); plain prose
  other           math and prose uncolored (Word and the like: Pandoc drops \color from equations)
colorterms-mode:
  auto        the default: the best output for the format, as above
  color       HTML only: inline {\color{#hex}...} even with MathJax (no CSS class, hover tip
              or dark-mode variant), for pages that drop the stylesheet
  monochrome  drops every color, for print or a grayscale check
]]

local function script_dir()
  if quarto and quarto.utils and quarto.utils.resolve_path then
    return nil
  end
  return pandoc.path.directory(PANDOC_SCRIPT_FILE)
end

local function palette_path()
  local dir = script_dir()
  if dir == nil then
    return quarto.utils.resolve_path("palette.json")
  end
  return pandoc.path.join({ dir, "palette.json" })
end

local function load_palette()
  local f = io.open(palette_path(), "r")
  if not f then
    error("colorterms: cannot read palette.json next to the filter")
  end
  local text = f:read("a")
  f:close()
  return pandoc.json.decode(text, false).colors
end

local terms = {} -- key -> {light, dark, label (string), label_inlines}
local mode = "auto"

local function is_format(name)
  if quarto and quarto.doc and quarto.doc.is_format then
    return quarto.doc.is_format(name)
  end
  return FORMAT:match(name) ~= nil
end

local function html_math_method()
  local m = PANDOC_WRITER_OPTIONS and PANDOC_WRITER_OPTIONS.html_math_method
  if type(m) == "table" then
    m = m.method
  end
  return tostring(m or "mathjax"):lower()
end

-- Markdown-like outputs keep TeX math as written, for a MathJax or KaTeX renderer downstream
local TEX_PASSTHROUGH = { "^gfm", "^commonmark", "^markdown", "^ipynb" }

local function passes_tex_through()
  if FORMAT:match("^markdown_strict") then
    return false -- no $ math in strict Markdown, so nothing would render the TeX
  end
  for _, pattern in ipairs(TEX_PASSTHROUGH) do
    if FORMAT:match(pattern) then
      return true
    end
  end
  return false
end

-- 6-digit #RRGGBB from a 3- or 6-digit hex code (LaTeX's HTML color model needs 6), or nil
local function normalize_hex(code)
  if code:match("^#%x%x%x%x%x%x$") then
    return code:upper()
  end
  local r, g, b = code:match("^#(%x)(%x)(%x)$")
  if r then
    return ("#" .. r .. r .. g .. g .. b .. b):upper()
  end
  return nil
end

-- "mathjax", "katex", "html", "latex", "typst", "tex", "monochrome" or "plain"
local function target()
  if mode == "monochrome" then
    return "monochrome"
  end
  if is_format("latex") or is_format("beamer") or is_format("pdf") then
    return "latex"
  end
  if is_format("typst") then
    return "typst"
  end
  if is_format("html") or is_format("revealjs") then
    local method = html_math_method()
    if method:match("katex") or (mode == "color" and method:match("mathjax")) then
      return "katex"
    elseif method:match("mathjax") then
      return "mathjax"
    end
    return "html"
  end
  if passes_tex_through() then
    return "tex"
  end
  return "plain"
end

local function trim(s)
  return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

local function add_header(fmt, text)
  if quarto and quarto.doc and quarto.doc.include_text then
    quarto.doc.include_text("in-header", text)
    return nil
  end
  return pandoc.RawBlock(fmt, text)
end

local function read_meta(meta)
  if meta["colorterms-mode"] then
    mode = trim(pandoc.utils.stringify(meta["colorterms-mode"]))
    if mode ~= "auto" and mode ~= "color" and mode ~= "monochrome" then
      error("colorterms: colorterms-mode '" .. mode .. "': use auto, color or monochrome")
    end
  end
  if not meta.colorterms then
    return nil
  end
  local palette = load_palette()
  local keys = {}
  for key, entry in pairs(meta.colorterms) do
    if not key:match("^%a[%w_-]*$") then
      error(
        "colorterms: term key '"
          .. key
          .. "': use letters, digits, '-' or '_', starting with a letter"
      )
    end
    local color = trim(pandoc.utils.stringify(entry.color or ""))
    local light, dark
    if palette[color] then
      light, dark = palette[color].light, palette[color].dark
    elseif normalize_hex(color) then
      light = normalize_hex(color)
      local dark_code = entry.dark and trim(pandoc.utils.stringify(entry.dark)) or color
      dark = normalize_hex(dark_code)
      if not dark then
        error(
          "colorterms: term '" .. key .. "' has dark color '" .. dark_code .. "', not a hex code"
        )
      end
    else
      error("colorterms: term '" .. key .. "' has unknown color '" .. color .. "'")
    end
    local label_inlines = entry.label and pandoc.Inlines(entry.label)
      or pandoc.Inlines({ pandoc.Str(key) })
    terms[key] = {
      light = light,
      dark = dark,
      label = pandoc.utils.stringify(label_inlines),
      label_inlines = label_inlines,
    }
    table.insert(keys, key)
  end
  table.sort(keys)

  local t = target()
  local header
  if t == "mathjax" or t == "katex" or t == "html" then
    local css = { "<style>", ".term { cursor: help; }" }
    for _, key in ipairs(keys) do
      -- light-dark() follows the page's color-scheme (Pandoc's template sets "light dark");
      -- body.quarto-dark covers Quarto's dark theme
      table.insert(
        css,
        string.format(
          ".term-%s { color: %s; color: light-dark(%s, %s); }",
          key,
          terms[key].light,
          terms[key].light,
          terms[key].dark
        )
      )
      table.insert(
        css,
        string.format("body.quarto-dark .term-%s { color: %s; }", key, terms[key].dark)
      )
    end
    table.insert(css, "</style>")
    header = add_header("html", table.concat(css, "\n"))
  elseif t == "latex" then
    local tex = { "\\usepackage{xcolor}" }
    for _, key in ipairs(keys) do
      table.insert(
        tex,
        string.format(
          "\\definecolor{term-%s}{HTML}{%s}",
          key,
          terms[key].light:gsub("#", ""):upper()
        )
      )
    end
    table.insert(tex, "\\providecommand{\\term}[2]{{\\color{term-#1}#2}}")
    table.insert(tex, "\\providecommand{\\termtext}[2]{\\textcolor{term-#1}{#2}}")
    header = add_header("latex", table.concat(tex, "\n"))
  end
  if header then
    local includes = meta["header-includes"]
    if includes == nil then
      includes = pandoc.MetaList({})
    elseif pandoc.utils.type(includes) ~= "List" then
      includes = pandoc.MetaList({ includes })
    end
    includes:insert(pandoc.MetaBlocks({ header }))
    meta["header-includes"] = includes
  end
  return meta
end

local function lookup(key)
  local t = terms[key]
  if not t then
    error(
      "colorterms: '" .. key .. "' is used but not defined under colorterms in the front matter"
    )
  end
  return t
end

-- Rewrite every \term{key}{body}, innermost first, with fn(key, body).
local function rewrite_terms(text, fn)
  local out, pos = {}, 1
  while true do
    local s, e, key = text:find("\\term%s*{([^{}]*)}%s*{", pos)
    if not s then
      break
    end
    local depth, i, close = 1, e + 1, nil
    while i <= #text do
      local c = text:sub(i, i)
      if c == "\\" then
        i = i + 2
      else
        if c == "{" then
          depth = depth + 1
        elseif c == "}" then
          depth = depth - 1
          if depth == 0 then
            close = i
            break
          end
        end
        i = i + 1
      end
    end
    if not close then
      error("colorterms: unbalanced braces after \\term{" .. key .. "} in: " .. text)
    end
    table.insert(out, text:sub(pos, s - 1))
    table.insert(out, fn(trim(key), rewrite_terms(text:sub(e + 1, close - 1), fn)))
    pos = close + 1
  end
  table.insert(out, text:sub(pos))
  return table.concat(out)
end

local function Math(el)
  if not el.text:find("\\term", 1, true) then
    return nil
  end
  local t = target()
  if t == "latex" then
    return nil -- the header defines \term
  end
  el.text = rewrite_terms(el.text, function(key, body)
    local term = lookup(key)
    if t == "mathjax" then
      -- \texttip shows the label on hover; escape braces the label might contain
      local tip = term.label:gsub("([{}])", "\\%1")
      return "\\texttip{\\class{term term-" .. key .. "}{" .. body .. "}}{" .. tip .. "}"
    elseif t == "katex" or t == "tex" then
      return "{\\color{" .. term.light .. "}" .. body .. "}"
    else
      -- monochrome, typst, html without MathJax/KaTeX, plain: no math color available
      return "{" .. body .. "}"
    end
  end)
  return el
end

local function colored(key, inlines)
  local term = lookup(key)
  local t = target()
  if t == "mathjax" or t == "katex" or t == "html" then
    return pandoc.Span(inlines, { class = "term term-" .. key, title = term.label })
  elseif t == "latex" then
    local out = pandoc.Inlines({ pandoc.RawInline("latex", "\\textcolor{term-" .. key .. "}{") })
    out:extend(inlines)
    out:insert(pandoc.RawInline("latex", "}"))
    return out
  elseif t == "typst" then
    local out =
      pandoc.Inlines({ pandoc.RawInline("typst", '#text(fill: rgb("' .. term.light .. '"))[') })
    out:extend(inlines)
    out:insert(pandoc.RawInline("typst", "]"))
    return out
  end
  return inlines
end

local function Span(el)
  local key = el.attributes.term
  if not key then
    return nil
  end
  el.attributes.term = nil
  if #el.classes == 0 and #el.attributes == 0 and el.identifier == "" then
    return colored(key, el.content)
  end
  -- keep the author's other attributes on an outer span
  el.content = pandoc.Inlines(colored(key, el.content))
  return el
end

local function walk_math(inlines)
  return pandoc.Inlines(inlines):walk({ Math = Math })
end

local function Div(el)
  if not el.classes:includes("colorterms-legend") then
    return nil
  end
  local keys = {}
  for key in pairs(terms) do
    table.insert(keys, key)
  end
  table.sort(keys)
  local items = {}
  for _, key in ipairs(keys) do
    -- the swatch carries the color; the label stays in body color so it reads in any mode
    -- Latin Modern has no ■, so LaTeX draws a rule
    local mark = target() == "latex" and pandoc.RawInline("latex", "\\rule{0.7em}{0.7em}")
      or pandoc.Str("■")
    local swatch = colored(key, pandoc.Inlines({ mark }))
    local line = pandoc.Inlines(swatch)
    line:insert(pandoc.Space())
    line:extend(walk_math(terms[key].label_inlines))
    table.insert(items, { pandoc.Plain(line) })
  end
  return pandoc.BulletList(items)
end

return {
  { Meta = read_meta },
  { Math = Math, Span = Span, Div = Div },
}
