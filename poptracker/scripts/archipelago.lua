local FINAL_BOSS = "@Planet 3/Final Boss/Warp Core"
local last_index = -1

local function key(name)
  return string.format(name, Archipelago.TeamNumber or 0, Archipelago.PlayerNumber)
end

local function set_section(code, available)
  local section = Tracker:FindObjectForCode(code)
  if section then
    section.AvailableChestCount = available and section.ChestCount or 0
    if Highlight and section.Highlight ~= nil then section.Highlight = Highlight.None end
  end
end

local function on_clear(slot_data)
  last_index = -1
  for _, code in pairs(ITEM_CODES) do
    local item = Tracker:FindObjectForCode(code)
    if item.Type == "consumable" then item.AcquiredCount = 0 else item.Active = false end
  end
  for _, code in pairs(LOCATION_CODES) do set_section(code, true) end
  set_section(FINAL_BOSS, true)
  Tracker:FindObjectForCode("warp_core").Active = false

  slot_data = slot_data or {}
  local combat = slot_data["combat_logic"]
  Tracker:FindObjectForCode("combat").Active = combat == nil or combat == true or combat == 1
  Tracker:FindObjectForCode("all_bosses").Active = slot_data["goal"] == 1

  if Archipelago.PlayerNumber and Archipelago.PlayerNumber > -1 then
    local keys = { key("xeodrifter_final_%d_%d"), key("_read_hints_%d_%d") }
    Archipelago:SetNotify(keys)
    Archipelago:Get(keys)
  end
end

local function on_item(index, item_id)
  if index <= last_index then return end
  last_index = index
  local item = ITEM_CODES[item_id] and Tracker:FindObjectForCode(ITEM_CODES[item_id])
  if not item then return end
  if item.Type == "consumable" then item.AcquiredCount = item.AcquiredCount + 1 else item.Active = true end
end

local function on_location(location_id)
  if LOCATION_CODES[location_id] then set_section(LOCATION_CODES[location_id], false) end
end

local function show_hints(hints)
  if not Highlight or type(hints) ~= "table" then return end
  local looks = { [0] = Highlight.Unspecified, [10] = Highlight.NoPriority, [20] = Highlight.Avoid,
                  [30] = Highlight.Priority, [40] = Highlight.None }
  for _, hint in ipairs(hints) do
    if hint.finding_player == Archipelago.PlayerNumber and LOCATION_CODES[hint.location] then
      local section = Tracker:FindObjectForCode(LOCATION_CODES[hint.location])
      if section then section.Highlight = hint.found and Highlight.None or looks[hint.status] or Highlight.Unspecified end
    end
  end
end

local function on_storage(name, value)
  if name == key("xeodrifter_final_%d_%d") then
    if value then
      Tracker:FindObjectForCode("warp_core").Active = true
      set_section(FINAL_BOSS, false)
    end
  elseif name == key("_read_hints_%d_%d") then
    show_hints(value)
  end
end

Archipelago:AddClearHandler("xeodrifter clear", on_clear)
Archipelago:AddItemHandler("xeodrifter item", on_item)
Archipelago:AddLocationHandler("xeodrifter location", on_location)
Archipelago:AddRetrievedHandler("xeodrifter retrieved", on_storage)
Archipelago:AddSetReplyHandler("xeodrifter set reply", on_storage)
