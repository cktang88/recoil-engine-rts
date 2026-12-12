-- Map anchors scale with the battlefield. Keep buildings and the deployment
-- gallery at their physical size, including offsets from the Citadel.
local width=Game and Game.mapSizeX or 6144
local scale=width/6144
local bases={[0]={960*scale,width/2},[1]={width-960*scale,width/2}}
local nodes={{1776,1872},{4368,1872},{3072,3072},{1776,4272},{4368,4272}}

for _,p in ipairs(nodes) do p[1],p[2]=p[1]*scale,p[2]*scale end

-- Keep the display pads in formation relative to the western Citadel.
-- The two 12x12 maps have only 300 units of flat ground behind the
-- Citadel. Spread the rear line along the apron instead of into the ridge.
local compactPads = {
  pike={-186,-306}, locust={-189,-161}, anvil={-204,315},
  harrow={-182,-445}, breaker={157,411}, warden={-171,441},
  skate={150,-410}, osprey={-15,167},
}
-- View fields after the pad coordinates are height, distance, pitch, yaw
-- and optional lateral framing allowance for asymmetrical equipment.
local units, roster, cost = {}, {}, {}
local function unit(name, role, size, price, seconds, radius, height, tactic, dx, dz, ...)
  if width==6144 and compactPads[name] then dx,dz=unpack(compactPads[name]) end
  units[#units+1]=name
  cost[name]=price
  roster[name]={role=role,size=size,seconds=seconds,radius=radius,height=height,
                tactic=tactic,view={bases[0][1]+dx,bases[0][2]+dz,...}}
end

unit("wisp","Skirmisher","Light",50,4,21,23,
  "Fast hover scout. Runs down isolated targets.",350,0,12,64,2.24,-.92)
unit("strider","Line mech","Medium",95,6,23,52,
  "Three-round bursts against ground and air.",250,-60,25,103,2.04,-1.22)
unit("bastion","Assault walker","Heavy",190,11,34,48,
  "Armored spearhead with explosive shells.",162,0,23,136,2.19,-1.28)
unit("lance","Siege crawler","Medium",145,9,29,31,
  "Bombards groups from behind the line.",100,180,17,142,2.19,-1.17)

unit("mite","Raider","Micro",24,2,11,11,
  "Cheap, fast relay runner. Avoid splash damage.",370,-158,6,42,2.16,-1.12)
unit("kiln","Riot walker","Medium",110,7,26,32,
  "Close-range heat bursts clear dense swarms.",273,152,16,108,2.16,-1.24)
unit("needle","Sharpshooter","Light",130,8,24,24,
  "Long-range beam picks off a single target.",170,-238,13,105,2.11,-.84)
unit("arc","EMP gunship","Light",125,8,32,19,
  "Stuns groups from the air. Cannot capture.",410,282,10,119,2.18,-1.16)

unit("mender","Repair drone","Light",80,5,18,27,
  "Repairs one nearby ally for 65 HP per second.",350,112,14,75,2.09,-1.14)
unit("aegis","Defense radar","Heavy",210,12,39,61,
  "Nearby allies take 35% less damage. Does not stack.",-15,-348,28,162,2.14,-1.17)
unit("tempest","Barrage carrier","Heavy",260,15,42,42,
  "Fires six guided rockets in a wide salvo.",13,382,22,168,2.19,-1.01)
unit("titan","Breakthrough mech","Colossal",560,27,57,121,
  "Twin heavy salvos. Slow and vulnerable to flanks.",400,-448,57,249,2.045,-2.53)

unit("pike","Pursuit tank","Light",72,5,20,17,
  "Quick laser passes. Chase retreating armor.",-165,-269,9,88,2.13,-1.06,7)
unit("jackal","Thermal car","Light",55,4,19,18,
  "Rush into heat range before the enemy can reload.",-158,0,11,83,2.10,-1.12,4)
unit("lynx","Raider mech","Light",39,3,17,39,
  "Fast burst fire. Raid unguarded mines.",-155,220,22,99,2.07,-1.14,13)
unit("locust","Shock spider","Light",90,6,18,21,
  "Stun a pack to open a path for raiders.",-298,-165,11,87,2.22,-1.10,6)

unit("anvil","Assault tank","Heavy",255,14,36,32,
  "Lead a charge. Absorb fire for lighter escorts.",-312,175,17,166,2.15,-1.11,18)
unit("harrow","Riot spider","Heavy",295,17,34,40,
  "Hold for 2s to brace and take 30% less damage.",-480,-180,21,153,2.19,-1.13,10)
unit("breaker","Barrage gun","Superheavy",405,22,46,42,
  "Saturate a distant position. Needs a screen.",-483,165,30,198,2.16,-1.22,16)
unit("warden","Flak carrier","Medium",140,8,31,39,
  "Prioritizes aircraft. Escort the slow siege line.",-184,411,21,151,2.12,-1.31,12)

unit("skate","Missile hover","Light",118,7,25,19,
  "Launch a tracking rocket, then pull back.",-167,-437,11,105,2.17,-1.16,2)
unit("osprey","Gunship","Heavy",305,17,41,29,
  "Sustained fire from above. Keep clear of flak.",-269,20,15,157,2.14,-1.04,3)

roster.arc.air,roster.osprey.air=true,true

local industry={
  extractor={label="Extractor",cost=80,seconds=7,hp=1050,size=5,radius=41,height=82,power=1,yield=6},
  generator={label="Generator",cost=110,seconds=9,hp=1350,size=5,radius=41,height=80,power=-6},
  factory={label="Factory",cost=210,seconds=14,hp=3200,size=8,radius=72,height=81,power=3},
}
-- Stable site indices identify both construction requests and production queues.
local pads={}
for side=0,1 do
  for _,z in ipairs({width/2-852,width/2+852}) do
    for i,kind in ipairs({"extractor","generator","factory"}) do
      local x=bases[0][1]+({60,252,468})[i]
      pads[#pads+1]={kind=kind,x=side==0 and x or width-x,z=z,team=side}
    end
  end
end
for i,p in ipairs(nodes) do
  local z=p[2]+(i<4 and -336 or 336)
  pads[#pads+1]={kind="extractor",x=p[1]-228,z=z,node=i}
  pads[#pads+1]={kind="factory",x=p[1]+216,z=z,node=i}
end

return {
  nodes=nodes,industry=industry,pads=pads,basePower=3,
  bases=bases,
  units=units,roster=roster,cost=cost,
  pages={"Core","Specialists","Reinforcements","Recon","Armor","Flight"},
  plans={
    {"Balanced","strider","mite","mender","kiln","lance","arc","pike","warden","needle","wisp","bastion","lynx",
     "aegis","anvil","skate","jackal","locust","tempest","harrow","osprey","breaker","titan"},
    {"Raiding","mite","wisp","lynx","jackal","arc","pike","locust","kiln","wisp","skate","mite","mender"},
    {"Siege","bastion","lance","needle","mender","tempest","strider","aegis","anvil","harrow","warden","breaker"},
    {"Titan","mender","titan","aegis","kiln","strider","arc"},
    {"Air wing","osprey","arc","skate","warden","mender"},
    {"Armored","anvil","pike","jackal","harrow","mender","warden","breaker"},
  },
  braceFactor=.70,shieldRadius=215,repairRadius=230,
  radius=182,goal=480,limit=52,frontierLimit=600,
}
