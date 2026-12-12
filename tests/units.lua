-- Assert cross-file contracts before launching Recoil. Use authored table keys
-- to catch typos before the engine applies defaults or normalizes field names.
local root="games/CalderaCommand.sdd/"
VFS={Include=function(path) return dofile(root..path) end}
function lowerkeys(t) return t end
local cfg=VFS.Include("config.lua")
local defs=VFS.Include("units/fleet.lua")
local deaths=VFS.Include("weapons/collapse.lua")
local effects=VFS.Include("gamedata/explosions.lua")
local graphics=VFS.Include("gamedata/resources.lua").graphics
local moves={}
for _,m in ipairs(VFS.Include("gamedata/movedefs.lua")) do moves[m.name]=m end

local function asset(path,magic)
    local file=assert(io.open(root..path,"rb"))
    local header=file:read(#magic)
    file:close()
    assert(header==magic,"bad file signature in "..path)
end
assert(#graphics.scars==6)
for _,path in ipairs(graphics.scars) do asset("bitmaps/"..path,"BM") end
local function sound(path)
    if path and path~="" then asset("sounds/"..path,"RIFF") end
end
local function effect(tag)
    local name=tag:match("^custom:(.+)$")
    assert(name and effects[name] and next(effects[name]),"unresolved effect "..tag)
end

-- Check nested effect spawners as well as the entry points used on a hit,
-- at a muzzle, along a trail or on destruction.
local count=0
for id,fx in pairs(effects) do
    count=count+1
    for part,emitter in pairs(fx) do
        local p=assert(emitter.properties,id.."."..part)
        if p.explosiongenerator then effect(p.explosiongenerator) end
        for key,value in pairs(p) do
            if key:match("texture$") then
                local path=graphics.groundfx[value] or graphics.projectiletextures[value]
                assert(path,id.." references missing texture "..value)
                if path:match("^caldera/") then asset("bitmaps/"..path,"\137PNG\r\n\26\n") end
            end
        end
    end
end
for _,death in pairs(deaths) do
    effect(death.explosiongenerator)
    sound(death.soundhit)
    -- Destruction must read at two timescales. Check the handoff to
    -- rising flame while the initial fire is still alive.
    local burst=effects[death.explosiongenerator:match("^custom:(.+)$")]
    local delay=burst.roll.properties.delay
    local roll=effects[burst.roll.properties.explosiongenerator:match("^custom:(.+)$")]
    assert(burst.flash.properties.particlelife<=delay and delay<burst.plasma.properties.particlelife)
    assert(roll.tongues.properties.texture=="ionfireball")
    assert(roll.column.properties.particlelife>roll.tongues.properties.particlelife)
    assert(burst.flash.properties.particlesize>burst.plasma.properties.particlesize)
end

local roster={}
assert(#cfg.units==22 and math.ceil(#cfg.units/4)==#cfg.pages,"production page size mismatch")
for _,name in ipairs(cfg.units) do
    local def=assert(defs[name],name)
    local card=assert(cfg.roster[name],name)
    assert(not roster[name] and cfg.cost[name]>0 and def.metalCost==cfg.cost[name],name)
    assert(card.seconds>0 and card.seconds%1==0 and card.radius>0 and card.height>0,name)
    local v=card.view
    assert((#v==6 or #v==7) and v[4]>0 and v[5]>math.pi/2,name.." inspection camera")
    if v[7] then assert(v[7]>0 and v[7]<v[4]*.2,name.." camera overhang") end
    assert((card.air or false)==def.canFly,name.." flight role")
    roster[name]=true
end
-- Match the pathing footprint of each reference unit, independent of
-- selection radius, close-up camera framing and collision volume.
for name,n in pairs({pike=3,jackal=2,lynx=2,locust=3,anvil=4,harrow=4,
                     breaker=4,warden=3,skate=3,osprey=3}) do
    assert(defs[name].footprintX==n and defs[name].footprintZ==n,name.." reference footprint")
end
assert(#cfg.plans>0)
local balanced={}
for i,plan in ipairs(cfg.plans) do
    assert(type(plan[1])=="string" and #plan>1,"empty production plan")
    for j=2,#plan do
        assert(roster[plan[j]],plan[1].." cannot train "..plan[j])
        if i==1 then balanced[plan[j]]=true end
    end
end
for name in pairs(roster) do assert(balanced[name],"Balanced omits "..name) end
for name,spec in pairs(cfg.industry) do
    local def=assert(defs[name],name)
    assert(def.health==spec.hp and def.metalCost==spec.cost and spec.seconds>0,name)
    assert(def.footprintX==spec.size and def.footprintZ==spec.size,name)
end

local armed=0
for name,d in pairs(defs) do
    assert(d.health>0 and d.name:lower()==name,name)
    assert(d.canMove==(roster[name]==true) and d.canMove==(d.speed>0),name.." mobility")
    if d.canMove and not d.canFly then
        local m=assert(moves[d.movementClass],name.." movement class")
        assert(m.footprintX==d.footprintX and m.footprintZ==d.footprintZ,name.." footprint")
    end
    assert(d.objectName==name..".s3o" and deaths[d.explodeAs] and deaths[d.selfDestructAs],name)
    asset("objects3d/"..d.objectName,"Spring unit\0")
    assert(loadfile(root.."scripts/"..d.script))
    if roster[name] or cfg.industry[name] then asset("ui/"..name..".png","\137PNG\r\n\26\n") end
    local canFire=name=="citadel" or (roster[name]==true and name~="mender" and name~="aegis")
    assert(d.canAttack==canFire and (d.weapons~=nil)==canFire,name.." attack role")
    if canFire then
        armed=armed+1
        local hit=effects["hit_"..name]
        local muzzle=effects["muzzle_"..name]
        -- Recoil matches any enabled environment flag. Mixing collision
        -- flags with air or ground makes misses behave like direct hits.
        for _,part in ipairs({"scuff","chips"}) do
            local c=hit[part]
            assert(c.unit==(part=="chips") and c.nounit==(part=="scuff"),name)
            assert(not (c.air or c.ground or c.water),name)
        end
        assert(muzzle.jet.properties.dir=="dir" and muzzle.core.properties.dir=="dir",name)
        assert(#d.weapons==1 and d.sfxTypes.explosionGenerators[1]=="custom:muzzle_"..name,name)
        for _,tag in ipairs(d.sfxTypes.explosionGenerators) do effect(tag) end
        local mount=d.weapons[1]
        local w=assert(d.weaponDefs[mount.def],name.." missing weapon definition")
        assert(w.turret and w.damage.default>0 and w.range>0 and w.reloadtime>0,name)
        assert(mount.fastQueryPointUpdate and mount.burstControlWhenOutOfArc==1,name.." salvo tracking")
        assert(w.fireTolerance<=1820,name.." loose tracking tolerance")
        assert(mount.onlyTargetCategory=="FLEET" or mount.onlyTargetCategory=="SURFACE",name)
        assert(w.soundStart and w.soundStart~="",name)
        sound(w.soundStart)
        sound(w.soundHit)
        effect(w.explosionGenerator)
        if w.cegTag then effect("custom:"..w.cegTag) end
    end
end
assert(defs.arc.canFly and defs.arc.weaponDefs.emitter.paralyzer,"Arc EMP role")
assert(armed==21,"expected twenty armed mobile units plus the Citadel")
assert(defs.locust.weaponDefs.emitter.paralyzer and not defs.locust.canFly)
assert(defs.osprey.canFly and defs.warden.weaponDefs.emitter.damage.airframe==108)
asset("unittextures/brdf_0.png","\137PNG\r\n\26\n")
print("Verified all unit definitions, plans, movement, scripts, assets and "..count.." effects")
