local cfg = VFS.Include("config.lua")
local defs = {}
local function chassis(id,name,size,hp,speed,volume)
  local mobile = speed>0
  local air = id=="arc"
  local armed = id~="relay" and id~="aegis" and id~="mender"
  local def = {
    name=name, description=name, objectName=id..".s3o", script="machine.lua",
    category=id=="relay" and "NODE" or air and "FLEET AIR" or "FLEET SURFACE",
    footprintX=size, footprintZ=size, health=hp, metalCost=cfg.cost[id] or 1000,
    energyCost=0, buildTime=1, sightDistance=780, seismicSignature=0,
    canMove=mobile,canPatrol=mobile,canGuard=mobile,canFight=mobile,
    canAttack=armed,canStop=true, canSelfDestruct=false, moveState=0,
    rSpeed=({needle=72,lance=41,tempest=36,wisp=96})[id],
    speed=speed, maxAcc=0.32,maxDec=0.45,
    turnRate=id=="wisp" and 1500 or 940, turnInPlace=true,
    turnInPlaceAngleLimit=92, turnInPlaceSpeedLimit=speed/60,
    maxSlope=40, maxWaterDepth=8, upright=not air,
    canFly=air,hoverAttack=air,airStrafe=false,cruiseAltitude=85,
    movementClass=mobile and not air and ("KBOT"..size) or nil,
    collisionVolumeType="CylY",collisionVolumeScales=volume,
    blocking=id~="relay", capturable=false,reclaimable=false,
    noAutoFire=false,autoHeal=0,idleAutoHeal=0,
    explodeAs=(size<=2 and "breakup" or size>=6 and "catastrophe" or "collapse"),
    selfDestructAs="collapse",
  }
  defs[id]=def
  return def
end
local function equip(unit,kind,range,damage,period,area,color,sound,opts)
  local artillery=kind=="Cannon"
  local beam=kind=="BeamLaser"
  local id=string.lower(unit.name)
  unit.sfxTypes={explosionGenerators={"custom:muzzle_"..id,id=="citadel" and "custom:meltdown" or (id=="titan" or id=="lance" or id=="bastion") and "custom:backblast" or nil}}
  unit.weaponDefs={ emitter={
    name="Armament",weaponType=kind,turret=true,range=range,
    fireTolerance=1820,damage={default=damage},reloadtime=period,areaOfEffect=area,
    avoidFriendly=false,avoidFeature=false,collideFriendly=false,collideFeature=false,
    collideNeutral=false,noSelfDamage=true,impulseFactor=0,craterMult=artillery and .3 or area>=40 and .1 or 0,
    rgbColor=color, rgbColor2="1 0.97 0.87",
    thickness=beam and 1.5 or 1.9,coreThickness=0.47,
    weaponVelocity=artillery and 390 or 820, duration=.065,
    beamTime=.15,beamTTL=9,beamDecay=.83,laserFlareSize=6,
    size=artillery and 5.5 or 2,stages=12,alphaDecay=.095,
    edgeEffectiveness=.55, predictBoost=1,
    explosionGenerator="custom:hit_"..id,
    cegTag=(artillery or id=="bastion" or id=="tempest" or id=="titan") and "trail_"..id or nil,
    soundStart=sound..".wav",soundStartVolume=4,
    soundHit=artillery and "blast.wav" or "",soundHitVolume=3,
  }}
  for k,v in pairs(opts or {}) do unit.weaponDefs.emitter[k]=v end
  local groundOnly=artillery or id=="mite" or id=="kiln" or id=="tempest"
  -- Recoil otherwise keeps firing an old burst through a target reversal.
  unit.weapons={{def="emitter",onlyTargetCategory=groundOnly and "SURFACE" or "FLEET",
                 fastQueryPointUpdate=true,burstControlWhenOutOfArc=1}}
end
equip(chassis("wisp","Wisp",2,350,132,"27 19 27"),"LaserCannon",245,17,.47,12,"1 .79 .35","pulse",
  {burst=2,burstRate=.085,thickness=1.1,weaponVelocity=1030,duration=.03,soundStartVolume=1.6})
equip(chassis("strider","Strider",3,880,90,"35 44 35"),"LaserCannon",340,42,1.38,18,"1 .62 .16","pulse",
  {burst=3,burstRate=.113,weaponVelocity=1130,duration=.038,thickness=1.6,soundStartVolume=2.3})
equip(chassis("bastion","Bastion",4,2450,54,"52 48 52"),"LaserCannon",365,276,1.78,53,"1 0.36 0.045","plasma")
equip(chassis("lance","Lance",3,530,62,"39 31 39"),"Cannon",680,410,3.9,94,"1 0.73 0.21","siege")
equip(chassis("mite","Mite",1,155,176,"15 10 17"),"LaserCannon",146,13,.30,8,"1 .89 .52","pulse",
  {thickness=1.03,duration=.03,soundStartVolume=1.7})
equip(chassis("kiln","Kiln",3,1240,78,"44 31 44"),"LaserCannon",205,56,1.55,84,"1 .19 .04","plasma",
  {burst=4,burstRate=.13,thickness=2.42,weaponVelocity=510,edgeEffectiveness=.72,soundStartVolume=1.9})
equip(chassis("needle","Needle",3,405,98,"32 21 45"),"BeamLaser",575,484,5.5,9,".65 .86 1","beam",
  {beamTime=.06,beamTTL=7,beamDecay=.79,thickness=1.5,minIntensity=1})
equip(chassis("arc","Arc",3,460,156,"48 16 38"),"LaserCannon",305,1390,4.4,112,".43 .67 1","pulse",
  {paralyzer=true,paralyzeTime=2.5,thickness=2.8,duration=.056})
chassis("mender","Mender",2,405,103,"29 24 27")
chassis("aegis","Aegis",4,1560,65,"60 49 58")
equip(chassis("tempest","Tempest",5,1420,54,"60 40 75"),"MissileLauncher",745,137,6.4,76,"1 .56 .13","launch",{
  burst=6,burstRate=.21,tracks=true,turnRate=8500,trajectoryHeight=.38,flightTime=4,
  startVelocity=140,weaponAcceleration=235,weaponVelocity=460,smokeTrail=false,
  sprayAngle=1300,dance=11,wobble=2300,soundStartVolume=2.6,
})
equip(chassis("titan","Titan",6,6800,42,"86 115 74"),"LaserCannon",465,390,2.65,70,"1 .52 .14","thunder",{
  burst=2,burstRate=.34,thickness=3.7,coreThickness=.66,weaponVelocity=840,duration=.053,
})
defs.titan.turnRate=475
defs.mite.turnRate=1920
equip(chassis("citadel","Citadel",9,11000,0,"129 133 129"),"LaserCannon",490,62,1,20,"1 .44 .12","plasma",
  {burst=4,burstRate=.14,weaponVelocity=1180,duration=.042,soundStartVolume=2.1})
chassis("relay","Relay",2,9999999,0,"32 64 32")
for id,s in pairs(cfg.industry) do
  local w=s.size*15
  local def=chassis(id,s.label,s.size,s.hp,0,w.." "..s.height.." "..w)
  def.script,def.canAttack,def.metalCost="industry.lua",false,s.cost
  def.levelGround=false
end
return lowerkeys(defs)
