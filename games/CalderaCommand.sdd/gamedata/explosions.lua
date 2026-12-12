-- All lifetimes are Recoil frames (30/s), sizes are radii in world units.
-- Particle billboards use premultiplied blending. Bright low-alpha stops add
-- light while the high-alpha parts of the smoke ramp obscure what's behind.
local fx = {}
local clear = "0 0 0 0"
local white = "1 .99 .91 .06"
local fire = "1 1 .82 .04   1 .76 .34 .06   .98 .44 .086 .10   .87 .23 .035 .12   .43 .08 .012 .08   0 0 0 0"
local smoke = ".12 .07 .04 .12   .26 .21 .18 .61   .20 .19 .18 .63   .12 .13 .14 .35   .061 .067 .073 .14   0 0 0 0"
local dust = ".19 .14 .08 .12   .28 .23 .18 .37   .15 .14 .13 .21   0 0 0 0"
local fragments = ".94 .43 .12 .42   .32 .16 .09 .94   .12 .105 .09 .98   .08 .079 .075 .89   0 0 0 0"
local colors = {
  wisp = {1,.79,.35},
  strider = {1,.62,.16},
  bastion = {1, .36, .045},
  lance = {1, .73, .21},
  citadel = {1,.44,.12},
  rupture = {1, .32, .06},
  mite = {1,.89,.52}, kiln = {1,.19,.04}, needle = {.65,.86,1},
  arc = {.43,.67,1}, tempest = {1,.56,.13}, titan = {1,.52,.14},
  pike = {.7,.92,1}, jackal = {1,.26,.05}, lynx = {1,.82,.52}, locust = {.42,.78,1},
  anvil = {1,.49,.13}, harrow = {1,.59,.21}, breaker = {1,.67,.24},
  warden = {1,.84,.52}, skate = {1,.56,.13}, osprey = {1,.68,.26},
}
local function stop(rgb,scale,alpha)
  return string.format("%.3f %.3f %.3f %.3f",rgb[1]*scale,rgb[2]*scale,rgb[3]*scale,alpha)
end
local function ion(rgb)
  return table.concat({white,stop(rgb,1,.11),stop(rgb,.44,.05),clear},"  ")
end
local function emitter(class,properties,count)
  return {class=class, count=count or 1, ground=true, air=true, water=true, properties=properties}
end
local function particles(texture,ramp,num,size,life,opts)
  opts=opts or {}
  local p={
    texture="ion"..texture, colormap=ramp, numparticles=num,
    particlesize=size, particlesizespread=0, sizegrowth=0, sizemod=1,
    particlelife=life, particlelifespread=0, airdrag=.95,
    particlespeed=.05, particlespeedspread=.08, gravity="0, 0, 0",
    emitvector="0, 1, 0", emitrot=0, emitrotspread=80,
  }
  for k,v in pairs(opts) do p[k]=v end
  if texture=="vortex" or texture=="fireball" then
    -- Finish a single 4x4 flipbook over the longest particle's lifetime.
    p.animparams="4, 4, "..(life+p.particlelifespread+1)
    p.rotparams=p.rotparams or "-65 r130, 0, r360"
  end
  return emitter("CSimpleParticleSystem",p)
end
local function flash(rgb,size,life)
  return particles("nova",ion(rgb),1,size,life,{sizemod=.94,rotparams="0, 0, -12 r24"})
end
local function sparks(rgb,num,size,life,speed)
  return particles("streak",ion(rgb),num,size,life,{
    directional=1, particlesizespread=size*.65, sizemod=.96,
    particlelifespread=life*.65, particlespeed=speed, particlespeedspread=speed*1.35,
    emitrot=16, emitrotspread=85, gravity="0, -.16, 0", airdrag=.94,
  })
end
-- Smoke inside a blast is backlit. Delay high opacity until the flame
-- front has cleared so dark puffs cannot punch holes in the bright phase.
local litSmoke=".61 .32 .09 .035   .57 .23 .048 .09   .37 .135 .031 .18   .24 .137 .085 .36   .17 .15 .136 .46   .084 .083 .081 .23   0 0 0 0"
local function cloud(num,size,life,speed,ramp)
  return particles("vortex",ramp or smoke,num,size,life,{
    particlesizespread=size*.6, particlelifespread=life*.3,
    particlespeed=speed, particlespeedspread=speed*.78, sizegrowth=size*.017,
    gravity=".018, .059, .009", airdrag=.89, emitrotspread=68,
  })
end
local function pressure(rgb,reach,life)
  -- This pass has conventional additive blending with source alpha.
  return emitter("CSimpleGroundFlash",{
    texture="ionpressure", size=reach*.21, sizegrowth=reach/life, ttl=life,
    colormap=table.concat({"1 .96 .8 .95",stop(rgb,1,.83),stop(rgb,.79,.28),clear},"  "),
    rotparams="0, 0, r360",
  })
end
local function delayed(id,count,delay,pos)
  return emitter("CExpGenSpawner",{explosiongenerator="custom:"..id,delay=delay,pos=pos},count)
end

-- Short contact sparks keep the rapid pulses and multi-frame beams legible.
fx.hit_wisp={
  arc=flash(colors.wisp,12,3), spray=sparks(colors.wisp,3,4,6,2.4),
  hiss=particles("vortex",".2 .14 .07 .14   .084 .094 .099 .31   0 0 0 0",1,7,15,
    {sizegrowth=.45,particlespeed=.65}),
}
fx.hit_strider={
  arc=flash(colors.strider,16,3), spray=sparks(colors.strider,4,5,8,2.7), debris=cloud(1,4,14,1.2),
}
fx.hit_citadel={
  arc=flash(colors.citadel,34,6), spray=sparks(colors.citadel,4,7,9,3),
  ions=particles("aura",ion(colors.citadel),3,3.5,12,{
    particlespeed=1.3, particlespeedspread=1.7, particlelifespread=4,
    gravity="0, .091, 0", sizemod=.94,
  }),
}

-- A fast flash and expanding front give way to slower fragments, embers
-- and buoyant smoke. Each additional burst has a new origin and spin.
local function blast(rgb,radius,fatal)
  local power=radius/65
  local life=fatal and 21 or 13
  local burst={
    -- A local white flash catches the silhouette, then the billowing
    -- fire carries the light. No fullscreen exposure change.
    flash=particles("aura","1 1 .93 .02   1 .96 .77 .04   1 .53 .14 .05   0 0 0 0",
      1,radius*(fatal and 1.27 or .74),fatal and 6 or 4,{sizemod=.92}),
    front=pressure(rgb,radius,15),
    plasma=particles("fireball",fire,4,(fatal and 26 or 19)*power,life,{
      particlesizespread=13*power, particlelifespread=5, sizegrowth=.88*power,
      particlespeed=1.85*power, particlespeedspread=2.6*power, airdrag=.91,
      emitrot=33,emitrotspread=53,gravity="0, .068, 0",
    }),
    shards=particles("shard",fragments,7,3.3*power,18,{
      particlesizespread=3.1*power, particlelifespread=11,
      particlespeed=2.5*power, particlespeedspread=2.7*power, airdrag=.974,
      gravity="0, -.27, 0", rotparams="590 r360, -160, r360", emitrot=19, emitrotspread=50,
    }),
    jets=sparks(rgb,math.floor(16*power),9.5*power,12,3.3*power),
    embers=particles("aura",fire,math.floor(13*power),2.4*power,19,{
      particlesizespread=1.4, particlelifespread=17, particlespeed=2.6*power,
      particlespeedspread=3.6*power, gravity="0, -.14, 0", airdrag=.94, emitrot=23,
    }),
    dust=particles("vortex",dust,5,10*power,22,{
      particlelifespread=8, particlespeed=5*power, particlespeedspread=1.1*power,
      emitrot=76, emitrotspread=14, sizegrowth=.76*power, airdrag=.87,
    }),
    smoke=cloud(2,11*power,30,1.7*power,litSmoke),
  }
  if fatal then
    burst.ignition=flash({1,.85,.52},radius*1.52,5)
    -- Offset the second wave so the fire rolls up through the smoke.
    burst.roll=delayed(radius<50 and "flareup_small" or "flareup",1,6,"0, 7, 0")
  end
  return burst
end
fx.hit_bastion=blast(colors.bastion,49)
fx.hit_lance=blast(colors.lance,74)
fx.hit_lance.rebound=delayed("aftershock",1,4,"0, 6, 0")
fx.aftershock={
  flare=flash(colors.rupture,42,8),
  jets=sparks(colors.lance,7,7,11,2.8),
  sparks=particles("fireball",fire,3,16,15,{
    particlespeed=1.6, particlespeedspread=1.9, particlelifespread=7,
    sizegrowth=.8, airdrag=.88, emitrotspread=73,
  }),
  soot=cloud(1,12,43,1.52,litSmoke),
}
local function flareup(k)
  return {
    tongues=particles("fireball",fire,3,23*k,20,{
      particlesizespread=14*k,particlelifespread=9,particlespeed=2.3*k,
      particlespeedspread=2*k,emitrot=24,emitrotspread=42,airdrag=.927,
      sizegrowth=.74*k,gravity="0, .063, 0",
    }),
    coals=particles("aura","1 .65 .17 .015   .91 .22 .018 .04   0 0 0 0",1,57*k,24,
      {sizegrowth=.48*k,particlespeed=.55,emitrotspread=15}),
    column=cloud(2,18*k,48,1.8*k,litSmoke),
  }
end
fx.flareup=flareup(1)
fx.flareup_small=flareup(.58)
fx.breakup=blast(colors.rupture,37,true)
fx.catastrophe=blast(colors.rupture,122,true)
fx.catastrophe.secondary=delayed("rupture",2,"2 i4","-26 r52, -21 r32, -26 r52")
fx.rupture=blast(colors.rupture,70,true)
fx.rupture.chain=delayed("aftershock",2,"3 i4","-15 r30, 2 r13, -15 r30")
-- The tower's core collapses a second time after the main hull ruptures.
fx.meltdown={
  wave=pressure(colors.citadel,218,23),
  arc=flash(colors.citadel,165,17),
  spray=sparks(colors.citadel,36,19,22,5.5),
  chain=delayed("aftershock",7,"1 i3","-48 r96, -80 r70, -48 r96"),
  core=delayed("rupture",1,13,"0, -24, 0"),
}

-- The gas follows the emitting piece. A narrow, very short core collapses
-- before the rolling ejecta from the same port have cleared the barrel.
local function muzzle(rgb,radius,ttl)
  local heavy=radius>=25
  local fx={
    glint=flash(rgb,1.05*radius,ttl),
    jet=emitter("CBitmapMuzzleFlame",{
      dir="dir", sidetexture="iondischarge", fronttexture="ionaura", frontoffset=.19,
      size=radius*.77, length=radius*1.64, sizegrowth=-.72, ttl=ttl,
      colormap=table.concat({white,stop(rgb,1,.12),stop(rgb,.57,.22),clear},"  "),
      rotparams="0, 0, r360",
    }),
    core=emitter("CBitmapMuzzleFlame",{
      dir="dir", sidetexture="ionjet", fronttexture="ionnova", frontoffset=.06,
      size=radius*.35, length=radius*1.16, sizegrowth=-.8, ttl=2,
      colormap=white.."  "..white.."  "..clear,
    }),
    spatter=particles("streak",ion(rgb),heavy and 6 or 3,radius*.26,4,{
      directional=1,emitvector="dir",emitrot=3,emitrotspread=27,
      particlespeed=radius*.14,particlespeedspread=radius*.19,airdrag=.88,
      particlesizespread=radius*.13,particlelifespread=4,gravity="0, -.11, 0",
    }),
  }
  if radius>=12 then
    fx.exhaust=particles("vortex",smoke,heavy and 3 or 1,radius*.23,heavy and 19 or 11,{
      emitvector="dir",emitrotspread=24,particlespeed=radius*.16,
      particlespeedspread=radius*.15,particlelifespread=6,
      sizegrowth=radius*.028,airdrag=.82,gravity="0, .086, 0",
    })
  end
  return fx
end
-- Heavy mounts disturb a low annulus of ground dust as the suspension loads.
fx.backblast={
  dust=particles("vortex",dust,11,7,23,{
    pos="0, 3, 0",emitrot=85,emitrotspread=6,particlespeed=3.8,particlespeedspread=2.7,
    sizegrowth=.56,particlelifespread=13,particlesizespread=8,gravity="0, .016, 0",airdrag=.89,
  }),
}
fx.muzzle_wisp=muzzle(colors.wisp,8,2)
fx.muzzle_strider=muzzle(colors.strider,13,2)
fx.muzzle_strider.gas=cloud(1,3,9,.83)
fx.muzzle_bastion=muzzle(colors.bastion,26,5)
fx.muzzle_bastion.vapor=cloud(1,5,16,.75)
fx.muzzle_lance=muzzle(colors.lance,40,6)
fx.muzzle_lance.vapor=cloud(3,7,22,1.35)
fx.muzzle_citadel=muzzle(colors.citadel,19,3)
-- Trail generators run once per projectile per frame.
fx.trail_bastion={wake=particles("aura","1 .42 .05 .08   .51 .07 .02 .04   0 0 0 0",1,14,5,{sizemod=.8})}
fx.trail_lance={
  wake=particles("aura",".76 .4 .07 .05   .34 .08 .02 .07   0 0 0 0",1,12,7,{sizemod=.87}),
  haze=particles("vortex",".31 .21 .11 .12   .12 .11 .1 .24   .048 .055 .06 .10   0 0 0 0",1,6,14,{
    particlesizespread=2, sizegrowth=.44, particlelifespread=4, gravity="0, .036, 0",
  }),
}
fx.muzzle_mite=muzzle(colors.mite,7,2)
fx.hit_mite={flare=flash(colors.mite,12,4),chips=sparks(colors.mite,3,3,5,1.6)}
fx.muzzle_kiln=muzzle(colors.kiln,21,4)
fx.hit_kiln={glow=flash(colors.kiln,35,7),jet=sparks(colors.kiln,7,6,8,2),
  heat=particles("fireball",fire,3,10,11,{sizegrowth=.64,particlespeed=1.5})}
fx.muzzle_needle=muzzle(colors.needle,26,6)
fx.hit_needle={flare=flash(colors.needle,33,5),spray=sparks(colors.needle,8,6,10,4.3)}
fx.muzzle_arc=muzzle(colors.arc,24,5)
fx.hit_arc={shock=pressure(colors.arc,105,13),core=flash(colors.arc,55,9),
  static=sparks(colors.arc,28,11,17,4.2),
  pulse=particles("aura",ion(colors.arc),7,12,17,{sizemod=.94,particlespeed=2.1,particlespeedspread=1.4})}
fx.muzzle_tempest=muzzle(colors.tempest,23,4)
fx.muzzle_tempest.steam=cloud(2,7,19,1.6)
fx.trail_tempest={wake=particles("aura",ion(colors.tempest),1,4,3,{sizemod=.74})}
fx.hit_tempest=blast(colors.tempest,37)
fx.muzzle_titan=muzzle(colors.titan,38,4)
fx.muzzle_titan.gas=cloud(5,8,25,1.91)
fx.hit_titan=blast(colors.titan,62)
fx.trail_titan={ribbon=particles("aura",ion(colors.titan),1,9,4,{sizemod=.74})}
-- Keep high-cadence bursts small enough to see through an entire salvo.
fx.muzzle_lynx=muzzle(colors.lynx,8,2)
fx.hit_lynx={arc=flash(colors.lynx,11,3),spray=sparks(colors.lynx,3,3,6,2.4)}
fx.muzzle_osprey=muzzle(colors.osprey,13,2)
fx.hit_osprey={arc=flash(colors.osprey,18,4),spray=sparks(colors.osprey,4,4,7,3.5)}
fx.muzzle_pike=muzzle(colors.pike,13,3)
fx.hit_pike={core=flash(colors.pike,19,4),spray=sparks(colors.pike,5,4,8,3.1)}
fx.muzzle_jackal=muzzle(colors.jackal,14,3)
fx.hit_jackal={arc=flash(colors.jackal,16,5),jet=sparks(colors.jackal,4,4,7,2),
  heat=particles("fireball",fire,2,6,9,{sizegrowth=.51,particlespeed=1.24})}
fx.muzzle_locust=muzzle(colors.locust,17,3)
fx.hit_locust={core=flash(colors.locust,32,6),static=sparks(colors.locust,16,9,11,3.6),
  shock=pressure(colors.locust,72,9)}
-- Flak bursts leave a tight gray puff behind the streaks. No ground flash
-- under a direct hit on an aircraft.
fx.muzzle_warden=muzzle(colors.warden,14,2)
fx.hit_warden={core=flash(colors.warden,21,5),spray=sparks(colors.warden,9,5,9,3.6),
  puff=cloud(2,7,18,1.2)}
fx.muzzle_anvil=muzzle(colors.anvil,31,4)
fx.muzzle_anvil.gas=cloud(3,7,18,1.64)
fx.hit_anvil=blast(colors.anvil,53)
fx.muzzle_harrow=muzzle(colors.harrow,29,5)
fx.muzzle_harrow.vapor=cloud(2,6,18,1.11)
fx.hit_harrow=blast(colors.harrow,61)
fx.muzzle_breaker=muzzle(colors.breaker,34,5)
fx.muzzle_breaker.gas=cloud(2,8,19,1.72)
fx.hit_breaker=blast(colors.breaker,48)
fx.muzzle_skate=muzzle(colors.skate,17,4)
fx.muzzle_skate.steam=cloud(2,6,16,1.45)
fx.hit_skate=blast(colors.skate,33)
-- Recoil matches environment flags by OR. Keep only one collision flag
-- here so a ground strike throws dirt and a direct hit strips hot metal.
local function onCollision(component,unit)
  component.air,component.ground,component.water=nil,nil,nil
  component.unit,component.nounit=unit,not unit
  return component
end
for name,rgb in pairs(colors) do
  local hit=fx["hit_"..name]
  if hit then
    local heavy=hit.shards~=nil
    local size=heavy and 1.6 or .9
    hit.chips=onCollision(particles("shard",fragments,heavy and 6 or 3,1.6*size,11,{
      particlesizespread=1.3*size,particlelifespread=7,gravity="0, -.24, 0",
      particlespeed=2.6,particlespeedspread=2.9,emitrot=28,emitrotspread=52,
      rotparams="550 r360, -140, r360",airdrag=.96,
    }),true)
    hit.scuff=onCollision(particles("vortex",dust,heavy and 6 or 3,6*size,14,{
      pos="0, 2, 0",particlespeed=1.1,particlespeedspread=2.4,
      particlelifespread=9,emitrot=16,emitrotspread=50,
      sizegrowth=.56,airdrag=.91,gravity="0, -.085, 0",
    }),false)
    if hit.dust then onCollision(hit.dust,false) end
    if hit.front then onCollision(hit.front,false) end
    if heavy then
      -- Preserve a silhouette through direct hits. Large smoke columns
      -- and the prolonged fireball are reserved for fatal ruptures.
      hit.plasma.properties.numparticles=2
      hit.smoke.properties.numparticles=2
      hit.smoke.properties.particlelife=22
      hit.jets.properties.numparticles=7
      hit.shards=onCollision(hit.shards,false)
    end
  end
end
return fx
