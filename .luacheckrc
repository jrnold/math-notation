-- Lint baseline: luacheck (warnings fail). Pandoc filters add the pandoc API to
-- read_globals: pandoc, PANDOC_VERSION, PANDOC_API_VERSION, FORMAT, ...
std = "lua54"
max_line_length = 100
codes = true
unused_secondaries = true
allow_defined_top = false
-- Pandoc and Quarto filter API (tools/*/_extensions/*/*.lua)
read_globals = {
  "pandoc",
  "quarto",
  "FORMAT",
  "PANDOC_VERSION",
  "PANDOC_API_VERSION",
  "PANDOC_SCRIPT_FILE",
  "PANDOC_WRITER_OPTIONS",
}
