-- Send a short, purely visual event. Recoil remains responsible for all
-- projectile motion, collision, damage and native particle emission.
function gadget:GetInfo()
  return {name="Caldera Command light events",layer=-3,enabled=true}
end
if not gadgetHandler:IsSyncedCode() then return false end

local last={}
-- Explosion precedes direct damage. Retain its contact point for the
-- current frame only. A delayed splash uses the attacker as a fallback.
local contact={}
local contactFrame=-1
function gadget:Initialize()
  for id in pairs(WeaponDefs) do
    Script.SetWatchExplosion(id,true)
    Script.SetWatchProjectile(id,true)
  end
end

function gadget:ProjectileCreated(pid,owner,weapon)
  if not owner or owner<0 then return end
  local frame=Spring.GetGameFrame()
  if last[owner] and frame-last[owner]<4 then return end
  local x,y,z=Spring.GetProjectilePosition(pid)
  if not x then return end
  weapon=weapon or Spring.GetProjectileDefID(pid)
  if weapon then
    last[owner]=frame
    SendToUnsynced("ionlight",weapon,x,y,z,frame,true)
  end
end

function gadget:Explosion(weapon,x,y,z,owner,pid)
  local frame=Spring.GetGameFrame()
  if frame~=contactFrame then contact,contactFrame={},frame end
  contact[pid or -1]={weapon,owner,x,y,z}
  SendToUnsynced("ionlight",weapon,x,y,z,frame,false)
  -- Instant beams may never have a moving projectile.
  if WeaponDefs[weapon] and WeaponDefs[weapon].type=="BeamLaser" and
      owner and owner>=0 and Spring.ValidUnitID(owner) and
      (not last[owner] or frame-last[owner]>=4) then
    local px,py,pz=Spring.GetUnitWeaponVectors(owner,1)
    if px then
      last[owner]=frame
      SendToUnsynced("ionlight",weapon,px,py,pz,frame,true)
    end
  end
  return false
end
-- Only real damage can move the rendered hull. Near misses can still
-- light the ground, but never trigger a reaction on an unaffected unit.
function gadget:UnitDamaged(id,def,team,damage,emp,weapon,pid,attacker)
  if damage<=0 or UnitDefs[def].name=="relay" then return end
  local frame=Spring.GetGameFrame()
  local _,_,_,x,y,z=Spring.GetUnitPosition(id,true)
  if not x then return end
  local c=frame==contactFrame and contact[pid or -1]
  local a,b,d
  if c and c[1]==weapon and c[2]==attacker then a,b,d=c[3],c[4],c[5] end
  if (not a or (a-x)^2+(d-z)^2<1) and attacker and attacker~=id then
    local _,_,_,ax,ay,az=Spring.GetUnitPosition(attacker,true)
    if ax then a,b,d=ax,ay,az end
  end
  if not a then return end
  SendToUnsynced("armorhit",id,def,frame,damage,emp,x,y,z,a-x,b-y,d-z)
end
function gadget:UnitDestroyed(id) last[id]=nil end
