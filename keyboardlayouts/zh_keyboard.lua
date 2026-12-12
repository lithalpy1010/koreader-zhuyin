--[[--

Chinese Zhuyin (Bopomofo, 注音) input method for KOReader.

Replaces the stock stroke keyboard (zh_keyboard.lua). The key layout follows
the standard Dachen (大千) arrangement, so all 41 symbols are on screen, with a
candidate bar on top:

    [‹] 候選字 候選字 候選字 候選字 候選字 候選字 候選字 候選字 候選字 候選字 [›]
     ㄅ ㄉ ˇ ˋ ㄓ ˊ ˙ ㄚ ㄞ ㄢ ㄦ
     ㄆ ㄊ ㄍ ㄐ ㄔ ㄗ ㄧ ㄛ ㄟ ㄣ
     ㄇ ㄋ ㄎ ㄑ ㄕ ㄘ ㄨ ㄜ ㄠ ㄤ
     ㄈ ㄌ ㄏ ㄒ ㄖ ㄙ ㄩ ㄝ ㄡ ㄥ

Typing: type a syllable (initial, medial, final, tone). The typed symbols are
shown in the text and the candidate bar lists the matching characters. Tap one
to enter it. ‹ › turn the pages of the bar.
Space enters the best match, which is also how a first tone is typed. If the
next syllable is started without choosing, the best match is used.
清除 removes the unfinished input (it does nothing when nothing is being
typed). Backspace removes one symbol at a time.

Traditional or simplified output: the key left of the comma in the bottom row.
It shows 簡 while the output is traditional (default); press it and it shows 繁
while the output is simplified (the key is highlighted). Same zhuyin, different
character table. The keyboard starts in traditional every time it opens.
Implementation: the key is a "shift" key, so the shift layer (layers 1 and 3)
means simplified and layers 2 and 4 mean traditional.

Needs, in the same folder (see build_zhuyin_data.py):
    zhuyin_ime.lua           input engine (copy of generic_ime.lua + bar methods)
    zh_zhuyin_data.lua       traditional table (required)
    zh_zhuyin_data_simp.lua  simplified table (optional; without it the
                             switch does nothing)

--]]

local IME = require("ui/data/keyboardlayouts/zhuyin_ime")
local Geom = require("ui/geometry")
local UIManager = require("ui/uimanager")
local util = require("util")
local _ = require("gettext")

local SHOW_CANDI_KEY = "keyboard_chinese_zhuyin_show_candidates"
local DATA_DIR = "frontend/ui/data/keyboardlayouts/"
local BAR_SLOTS = 10      -- candidate keys in the bar
local BAR_MAX = 300       -- most candidates collected for one syllable
local TOKEN_PREV = "{prev}"
local TOKEN_NEXT = "{next}"
local TOKEN_CLEAR = "{clear}"

local SYMBOLS = {
    "ㄅ", "ㄆ", "ㄇ", "ㄈ", "ㄉ", "ㄊ", "ㄋ", "ㄌ", "ㄍ", "ㄎ", "ㄏ",
    "ㄐ", "ㄑ", "ㄒ", "ㄓ", "ㄔ", "ㄕ", "ㄖ", "ㄗ", "ㄘ", "ㄙ",
    "ㄧ", "ㄨ", "ㄩ",
    "ㄚ", "ㄛ", "ㄜ", "ㄝ", "ㄞ", "ㄟ", "ㄠ", "ㄡ", "ㄢ", "ㄣ", "ㄤ", "ㄥ", "ㄦ",
    "ˊ", "ˇ", "ˋ", "˙",
}
local key_map = {}
for _idx, sym in ipairs(SYMBOLS) do
    key_map[sym] = sym
end

-- Candidates inside the text, like "你[妳擬]": off by default (the bar shows them).
local function show_candi()
    return G_reader_settings:isTrue(SHOW_CANDI_KEY)
end

local function new_ime(code_map)
    return IME:new{
        code_map = code_map,
        key_map = key_map,
        show_candi_callback = show_candi,
        separator = "分隔",
        switch_char = "下一字",
        show_code_on_stage = true,
    }
end

-- Traditional table: required. Simplified table: optional.
local ime_trad = new_ime(dofile(DATA_DIR .. "zh_zhuyin_data.lua"))
local ime_simp
do
    local ok, simp_map = pcall(dofile, DATA_DIR .. "zh_zhuyin_data_simp.lua")
    if ok and type(simp_map) == "table" then
        ime_simp = new_ime(simp_map)
    end
end

-- Output script follows the keyboard layer: odd layers (shift) = simplified.
-- It is updated by the toggle key below each time the keys are drawn.
local simplified_mode = false
local active_ime = ime_trad

local function current_ime()
    if simplified_mode and ime_simp then
        return ime_simp
    end
    return ime_trad
end

-- The candidate stack is shared by both tables. When the script was switched
-- while an input was unfinished, finish it with the table that started it.
local function sync_ime(inputbox)
    local want = current_ime()
    if active_ime ~= want then
        active_ime:separate(inputbox)
        active_ime = want
    end
    return want
end

------------------------------------------------------------------------------
-- Candidate bar
------------------------------------------------------------------------------

local bar_list = {}       -- candidates shown (all pages)
local bar_page = 1
local refresh_pending = false

-- Remember the keyboard widget that is being drawn, so the bar can redraw it.
local current_kb
do
    local ok, VirtualKeyboard = pcall(require, "ui/widget/virtualkeyboard")
    if ok and type(VirtualKeyboard) == "table" and not VirtualKeyboard._zhuyin_addkeys_patched then
        VirtualKeyboard._zhuyin_addkeys_patched = true
        local orig_addKeys = VirtualKeyboard.addKeys
        VirtualKeyboard.addKeys = function(self, ...)
            current_kb = self
            return orig_addKeys(self, ...)
        end
    end
end

local function refresh_bar(inputbox)
    refresh_pending = false
    local ok, err = pcall(function()
        local kb
        if current_kb and current_kb.inputbox == inputbox then
            kb = current_kb
        else
            kb = inputbox.keyboard
        end
        if not kb or not kb.initLayer then
            return
        end
        local new_list = current_ime():getBarCandidates(BAR_MAX)
        if #bar_list == 0 and #new_list == 0 then
            return -- nothing to show before or after
        end
        bar_list = new_list
        local max_page = math.max(1, math.ceil(#bar_list / BAR_SLOTS))
        if bar_page > max_page then
            bar_page = max_page
        end
        kb:initLayer() -- redraw the keys; the bar labels are read from bar_list
        local d = kb.dimen
        local rows = #kb.KEYS
        UIManager:setDirty(kb, function()
            return "ui", Geom:new{ x = d.x, y = d.y, w = d.w, h = math.ceil(d.h / rows) }
        end)
    end)
    if not ok then
        require("logger").warn("zh_zhuyin: bar refresh failed:", err)
    end
end

local function schedule_bar_refresh(inputbox)
    if refresh_pending then
        return
    end
    refresh_pending = true
    -- after the key tap has been fully handled
    UIManager:nextTick(function()
        refresh_bar(inputbox)
    end)
end

-- Returns true if the char was a candidate bar key.
local function handle_bar_token(inputbox, char)
    if char == TOKEN_PREV then
        bar_page = math.max(1, bar_page - 1)
        schedule_bar_refresh(inputbox)
        return true
    elseif char == TOKEN_NEXT then
        if bar_page * BAR_SLOTS < #bar_list then
            bar_page = bar_page + 1
        end
        schedule_bar_refresh(inputbox)
        return true
    end
    if char == TOKEN_CLEAR then
        local ime = sync_ime(inputbox)
        if ime:hasCandidates() then
            -- same as a swipe north on the old separator key: drop the unfinished input
            ime:wrappedAddChars(inputbox, ime.local_del)
        end
        bar_page = 1
        schedule_bar_refresh(inputbox)
        return true
    end
    local n = tonumber(string.match(char, "^{c(%d+)}$"))
    if n then
        local cand = bar_list[(bar_page - 1) * BAR_SLOTS + n]
        if cand then
            sync_ime(inputbox):selectCandidate(inputbox, cand)
            bar_page = 1
            schedule_bar_refresh(inputbox)
        end
        return true
    end
    return false
end

------------------------------------------------------------------------------
-- Input box wrapping
------------------------------------------------------------------------------

local genMenuItems = function(self)
    return {
        {
            text = _("Show candidates in the text"),
            checked_func = show_candi,
            callback = function()
                G_reader_settings:flipNilOrFalse(SHOW_CANDI_KEY)
            end,
        },
    }
end

local wrappedAddChars = function(inputbox, char)
    if handle_bar_token(inputbox, char) then
        return
    end
    bar_page = 1
    sync_ime(inputbox):wrappedAddChars(inputbox, char)
    schedule_bar_refresh(inputbox)
end

local function separate(inputbox)
    sync_ime(inputbox):separate(inputbox)
    schedule_bar_refresh(inputbox)
end

local function wrappedDelChar(inputbox)
    bar_page = 1
    sync_ime(inputbox):wrappedDelChar(inputbox)
    schedule_bar_refresh(inputbox)
end

local function clear_stack(inputbox)
    ime_trad:clear_stack()
    if ime_simp then
        ime_simp:clear_stack()
    end
    bar_page = 1
    if inputbox then
        schedule_bar_refresh(inputbox)
    end
end

local wrapInputBox = function(inputbox)
    if inputbox._zh_zhuyin_wrapped == nil then
        inputbox._zh_zhuyin_wrapped = true
        bar_list = {}
        bar_page = 1
        refresh_pending = false
        local wrappers = {}

        -- Delete text.
        table.insert(wrappers, util.wrapMethod(inputbox, "delChar",          wrappedDelChar,   nil))
        table.insert(wrappers, util.wrapMethod(inputbox, "delToStartOfLine", nil, clear_stack))
        table.insert(wrappers, util.wrapMethod(inputbox, "clear",            nil, clear_stack))
        -- Navigation.
        table.insert(wrappers, util.wrapMethod(inputbox, "leftChar",  nil, separate))
        table.insert(wrappers, util.wrapMethod(inputbox, "rightChar", nil, separate))
        table.insert(wrappers, util.wrapMethod(inputbox, "upLine",    nil, separate))
        table.insert(wrappers, util.wrapMethod(inputbox, "downLine",  nil, separate))
        -- Move to other input box.
        table.insert(wrappers, util.wrapMethod(inputbox, "unfocus",         nil, separate))
        table.insert(wrappers, util.wrapMethod(inputbox, "onCloseKeyboard", nil, separate))
        -- Gestures to move cursor.
        table.insert(wrappers, util.wrapMethod(inputbox, "onTapTextBox",    nil, separate))
        table.insert(wrappers, util.wrapMethod(inputbox, "onHoldTextBox",   nil, separate))
        table.insert(wrappers, util.wrapMethod(inputbox, "onSwipeTextBox",  nil, separate))
        -- Others
        table.insert(wrappers, util.wrapMethod(inputbox, "onSwitchingKeyboardLayout", nil, separate))

        -- addChars is the only method we need a more complicated wrapper for.
        table.insert(wrappers, util.wrapMethod(inputbox, "addChars", wrappedAddChars, nil))

        return function()
            if inputbox._zh_zhuyin_wrapped then
                for _idx, wrapper in ipairs(wrappers) do
                    wrapper:revert()
                end
                inputbox._zh_zhuyin_wrapped = nil
            end
        end
    end
end

------------------------------------------------------------------------------
-- Keys
------------------------------------------------------------------------------

-- A key has four layers: 1 shift, 2 normal, 3 symbol+shift, 4 symbol.
-- Shift only marks "simplified" here, so layers 1 and 3 repeat layers 2 and 4.
local function key(normal, symbol)
    return { normal, normal, symbol, symbol }
end

local function clear_key()
    return { TOKEN_CLEAR, TOKEN_CLEAR, TOKEN_CLEAR, TOKEN_CLEAR, label = "清除", width = 2.0 }
end

-- Traditional/simplified toggle. A shift key: pressing it flips the shift
-- layer. Its label is computed whenever the keyboard draws its keys, and that
-- is also where the current script is recorded.
local toggle_key = setmetatable({}, {
    __index = function(_t, layer)
        if type(layer) ~= "number" then
            return nil
        end
        local simplified = (layer % 2 == 1)
        simplified_mode = simplified
        return simplified and "繁" or "簡"
    end,
})

-- One key of the candidate bar. Its label is read from bar_list each time the
-- keyboard draws its keys; tapping it sends a token that wrappedAddChars
-- turns into "use this candidate".
local function candidate_key(n)
    local token = "{c" .. n .. "}"
    return setmetatable({}, {
        __index = function(_t, k)
            if type(k) == "number" then
                return token
            elseif k == "label" then
                return bar_list[(bar_page - 1) * BAR_SLOTS + n] or "　"
            end
            return nil
        end,
    })
end

local function bar_row()
    local row = {
        { TOKEN_PREV, TOKEN_PREV, TOKEN_PREV, TOKEN_PREV, label = "‹" },
    }
    for n = 1, BAR_SLOTS do
        table.insert(row, candidate_key(n))
    end
    table.insert(row, { TOKEN_NEXT, TOKEN_NEXT, TOKEN_NEXT, TOKEN_NEXT, label = "›" })
    return row
end

-- Every row adds up to 12 key widths.
return {
    min_layer = 1,
    max_layer = 4,
    shiftmode_keys = {["簡"] = true, ["繁"] = true},
    symbolmode_keys = {["123"] = true},
    utf8mode_keys = {["🌐"] = true},
    keys = {
        -- candidate bar
        bar_row(),
        -- first row (symbol layer: digits)
        {
            key("ㄅ", "1"), key("ㄉ", "2"), key("ˇ", "3"), key("ˋ", "4"),
            key("ㄓ", "5"), key("ˊ", "6"), key("˙", "7"), key("ㄚ", "8"),
            key("ㄞ", "9"), key("ㄢ", "0"), key("ㄦ", "-"),
            { label = "", bold = false }, -- backspace
        },
        -- second row (symbol layer: Chinese punctuation)
        {
            key("ㄆ", "，"), key("ㄊ", "。"), key("ㄍ", "、"), key("ㄐ", "？"),
            key("ㄔ", "！"), key("ㄗ", "："), key("ㄧ", "；"), key("ㄛ", "「"),
            key("ㄟ", "」"), key("ㄣ", "…"),
            { label = "←" },
            { label = "→" },
        },
        -- third row
        {
            key("ㄇ", "（"), key("ㄋ", "）"), key("ㄎ", "《"), key("ㄑ", "》"),
            key("ㄕ", "“"), key("ㄘ", "”"), key("ㄨ", "‘"), key("ㄜ", "’"),
            key("ㄠ", "—"), key("ㄤ", "～"),
            clear_key(),
        },
        -- fourth row
        {
            key("ㄈ", "@"), key("ㄌ", "#"), key("ㄏ", "$"), key("ㄒ", "%"),
            key("ㄖ", "&"), key("ㄙ", "*"), key("ㄩ", "+"), key("ㄝ", "="),
            key("ㄡ", "/"), key("ㄥ", "_"),
            key("，", ","), key("。", "."),
        },
        -- fifth row
        {
            { label = "123" },
            { label = "🌐" },
            toggle_key,
            { label = "空格", " ", " ", " ", " ", width = 5.0 },
            key("？", "?"),
            key("！", "!"),
            { label = "⮠", "\n", "\n", "\n", "\n", width = 2.0, bold = true }, -- return
        },
    },

    wrapInputBox = wrapInputBox,
    genMenuItems = genMenuItems,
}
