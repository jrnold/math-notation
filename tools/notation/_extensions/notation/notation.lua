--[[
notation: the house-style math macros (macros.json) for Quarto and Pandoc.

Front matter:
  filters: [notation]
  notation-profile: ml      # house (default) or ml; ml adds the ML profile to the house style

Output by format:
  HTML (MathJax)  a hidden \def block at the top of the body; MathJax keeps definitions page-wide
  HTML (KaTeX)    the same with \gdef, which KaTeX needs to share macros across expressions
  LaTeX / PDF     \newcommand lines in the header (a clash with another package is an error, on purpose)
  other           macros expanded in place in each formula (Typst, Word, GitHub Markdown)
]]

local function macros_path()
  if quarto and quarto.utils and quarto.utils.resolve_path then
    return quarto.utils.resolve_path("macros.json")
  end
  return pandoc.path.join({ pandoc.path.directory(PANDOC_SCRIPT_FILE), "macros.json" })
end

local function load_profiles()
  local f = io.open(macros_path(), "r")
  if not f then
    error("notation: cannot read macros.json next to the filter")
  end
  local text = f:read("a")
  f:close()
  return pandoc.json.decode(text, false)
end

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

local macros = {}
local target = "other"

-- a macro's body for this target: "bodies" may override "body" for latex and katex
local function body_for(m)
  return (m.bodies and m.bodies[target]) or m.body
end

local function Meta(meta)
  local profile = meta["notation-profile"] and pandoc.utils.stringify(meta["notation-profile"])
    or "house"
  local data = load_profiles()
  local profiles = data.profiles
  if not profiles[profile] then
    error("notation: unknown notation-profile '" .. profile .. "'; use house or ml")
  end
  local names = profile == "house" and { "house" } or { "house", profile }
  for _, name in ipairs(names) do
    for _, m in ipairs(profiles[name].macros) do
      table.insert(macros, m)
    end
  end

  if is_format("latex") or is_format("beamer") or is_format("pdf") then
    target = "latex"
    local lines = { data.latex_preamble }
    for _, m in ipairs(macros) do
      table.insert(lines, "\\newcommand{\\" .. m.name .. "}{" .. body_for(m) .. "}")
    end
    local tex = table.concat(lines, "\n")
    if quarto and quarto.doc and quarto.doc.include_text then
      quarto.doc.include_text("in-header", tex)
    else
      local includes = meta["header-includes"]
      if includes == nil then
        includes = pandoc.MetaList({})
      elseif pandoc.utils.type(includes) ~= "List" then
        includes = pandoc.MetaList({ includes })
      end
      includes:insert(pandoc.MetaBlocks({ pandoc.RawBlock("latex", tex) }))
      meta["header-includes"] = includes
    end
    return meta
  elseif is_format("html") or is_format("revealjs") then
    target = html_math_method():match("katex") and "katex" or "mathjax"
  end
  return nil
end

local function Pandoc(doc)
  if target ~= "mathjax" and target ~= "katex" then
    return nil
  end
  local def = target == "katex" and "\\gdef" or "\\def"
  local parts = {}
  for _, m in ipairs(macros) do
    table.insert(parts, def .. "\\" .. m.name .. "{" .. body_for(m) .. "}")
  end
  local block = pandoc.Div(
    { pandoc.Plain({ pandoc.Math("InlineMath", table.concat(parts, " ")) }) },
    { class = "hidden notation-macros", style = "display:none", ["aria-hidden"] = "true" }
  )
  doc.blocks:insert(1, block)
  return doc
end

-- For formats without a TeX macro mechanism, expand each macro where it is used.
local function Math(el)
  if target ~= "other" or not el.text:find("\\", 1, true) then
    return nil
  end
  local text = el.text
  for _, m in ipairs(macros) do
    -- braces keep X^\T and similar single-token uses valid; operatorname* keeps its limits unbraced
    local b = body_for(m)
    local body = b:find("^\\operatorname%*") and b or ("{" .. b .. "}")
    text = text:gsub("\\" .. m.name .. "%f[^%a]", (body:gsub("%%", "%%%%")))
  end
  el.text = text
  return el
end

return {
  { Meta = Meta },
  { Math = Math },
  { Pandoc = Pandoc },
}
