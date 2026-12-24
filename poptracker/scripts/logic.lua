-- Upgrades the tougher bosses expect when Combat Logic is on.
-- Used as an optional rule, so a boss you can reach but are weak for shows as a sequence break.
function power(needed)
  if Tracker:ProviderCountForCode("combat") == 0 then return true end
  return Tracker:ProviderCountForCode("health") + Tracker:ProviderCountForCode("gun") >= tonumber(needed)
end

local BOSSES = {
  "@Planet 1/First Boss/Boss",
  "@Planet 1/East Boss/Boss",
  "@Planet 2/West Boss/Boss",
  "@Planet 2/North Boss/Boss",
  "@Planet 3/Far Boss/Boss",
  "@Planet 3/Warp Core Thief/Boss",
  "@Planet 4/Boss/Boss",
}

-- With the "All Bosses" goal the Final Boss only counts once the other seven are beaten.
function goal_bosses()
  if Tracker:ProviderCountForCode("all_bosses") == 0 then return true end
  for _, code in ipairs(BOSSES) do
    local section = Tracker:FindObjectForCode(code)
    if section and section.AvailableChestCount > 0 then return false end
  end
  return true
end
