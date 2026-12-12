local root=piece("root")
local kind=UnitDefs[unitDefID].name
local spec=VFS.Include("config.lua").industry[kind]

local function assemble(parts)
  while (Spring.GetUnitRulesParam(unitID,"built") or 0)<1 do
    local progress=Spring.GetUnitRulesParam(unitID,"built") or 0
    Move(root,y_axis,-spec.height*.8*(1-progress),spec.height/spec.seconds)
    Sleep(250)
  end
  Move(root,y_axis,0,10)
  local rotor=parts.fan or parts.rotor
  local active,dir=false,1
  while true do
    local working=Spring.GetUnitRulesParam(unitID,"working")==1
    if active~=working then
      active=working
      if active then Spin(rotor,y_axis,kind=="extractor" and .9 or 4,2)
      else
        StopSpin(rotor,y_axis,2)
        if parts.gantry then Move(parts.gantry,z_axis,0,8) end
      end
    end
    if active and parts.gantry then
      Move(parts.gantry,z_axis,12*dir,10)
      WaitForMove(parts.gantry,z_axis)
      dir=-dir
    end
    Sleep(300)
  end
end

function script.Create()
  local parts=Spring.GetUnitPieceMap(unitID)
  for name,index in pairs(parts) do
    if name:sub(1,4)=="far_" or parts["mid_"..name] then Hide(index) end
  end
  Move(root,y_axis,-spec.height*.8)
  StartThread(assemble,parts)
end

function script.Killed() return 0 end
