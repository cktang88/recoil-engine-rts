-- Send a short, purely visual event. Recoil remains responsible for all
-- projectile motion, collision, damage and native particle emission.
function gadget:GetInfo()
  return {name="Caldera Command light events",layer=-3,enabled=true}
end
if not gadgetHandler:IsSyncedCode() then return false end

local last={}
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

function gadget:Explosion(weapon,x,y,z,owner)
  local frame=Spring.GetGameFrame()
  SendToUnsynced("ionlight",weapon,x,y,z,frame,false)
  -- Instant beams may never have a moving projectile.
  if owner and owner>=0 and Spring.ValidUnitID(owner) and
      (not last[owner] or frame-last[owner]>=4) then
    local px,py,pz=Spring.GetUnitWeaponVectors(owner,1)
    if px then
      last[owner]=frame
      SendToUnsynced("ionlight",weapon,px,py,pz,frame,true)
    end
  end
  return false
end
function gadget:UnitDestroyed(id) last[id]=nil end
