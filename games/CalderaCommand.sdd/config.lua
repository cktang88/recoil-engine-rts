-- Every card, production line and display pad uses the same roster index.
-- The last six values frame a live unit on Caldera (x,z,height,range,tilt,yaw).
local units, roster, cost = {}, {}, {}
local function unit(name, role, size, price, seconds, radius, height, tactic, ...)
  units[#units+1]=name
  cost[name]=price
  roster[name]={role=role,size=size,seconds=seconds,radius=radius,height=height,
                tactic=tactic,view={...}}
end

unit("wisp","Skirmisher","Light",50,4,21,23,
  "Fast hover scout. Runs down isolated targets.",990,2048,12,64,2.24,-.92)
unit("strider","Line mech","Medium",95,6,23,52,
  "Three-round bursts against ground and air.",890,1988,25,103,2.04,-1.22)
unit("bastion","Assault walker","Heavy",190,11,34,48,
  "Armored spearhead with explosive shells.",802,2048,23,136,2.19,-1.28)
unit("lance","Siege crawler","Medium",145,9,29,31,
  "Bombards groups from behind the line.",740,2228,17,142,2.19,-1.17)

unit("mite","Raider","Micro",24,2,11,11,
  "Cheap, fast relay runner. Avoid splash damage.",1010,1890,6,42,2.16,-1.12)
unit("kiln","Riot walker","Medium",110,7,26,32,
  "Close-range heat bursts clear dense swarms.",913,2200,16,108,2.16,-1.24)
unit("needle","Sharpshooter","Light",130,8,24,24,
  "Long-range beam picks off a single target.",810,1810,13,105,2.11,-.84)
unit("arc","EMP gunship","Light",125,8,32,19,
  "Stuns groups from the air. Cannot capture.",1050,2330,10,119,2.18,-1.16)

unit("mender","Repair drone","Light",80,5,18,27,
  "Repairs one nearby ally for 65 HP per second.",990,2160,14,75,2.09,-1.14)
unit("aegis","Defense radar","Heavy",210,12,39,61,
  "Nearby allies take 35% less damage. Does not stack.",625,1700,28,162,2.14,-1.17)
unit("tempest","Barrage tank","Heavy",260,15,42,42,
  "Fires six guided rockets in a wide salvo.",653,2430,22,168,2.19,-1.01)
unit("titan","Breakthrough mech","Colossal",560,27,57,121,
  "Twin heavy salvos. Slow and vulnerable to flanks.",1040,1600,57,249,2.045,-2.53)

local nodes={{1184,1248},{2912,1248},{2048,2048},{1184,2848},{2912,2848}}
local industry={
  extractor={label="Extractor",cost=80,seconds=7,hp=1050,size=5,radius=41,height=82,power=1,yield=6},
  generator={label="Generator",cost=110,seconds=9,hp=1350,size=5,radius=41,height=80,power=-6},
  factory={label="Factory",cost=210,seconds=14,hp=3200,size=8,radius=72,height=81,power=3},
}
-- Stable site indices identify both construction requests and production queues.
local pads={}
for side=0,1 do
  for _,z in ipairs({1480,2616}) do
    for i,kind in ipairs({"extractor","generator","factory"}) do
      local x=({680,808,952})[i]
      pads[#pads+1]={kind=kind,x=side==0 and x or 4096-x,z=z,team=side}
    end
  end
end
for i,p in ipairs(nodes) do
  local z=p[2]+(i<4 and -224 or 224)
  pads[#pads+1]={kind="extractor",x=p[1]-152,z=z,node=i}
  pads[#pads+1]={kind="factory",x=p[1]+144,z=z,node=i}
end

return {
  nodes=nodes,industry=industry,pads=pads,basePower=3,
  bases={[0]={640,2048},[1]={3456,2048}},
  units=units,roster=roster,cost=cost,
  pages={"Core","Specialists","Reinforcements"},
  plans={
    {"Balanced","strider","mite","mender","kiln","lance","arc","needle","wisp","bastion","aegis","tempest","titan"},
    {"Raiding","mite","wisp","arc","mite","kiln","wisp","needle","mite","mender"},
    {"Siege","bastion","lance","needle","mender","tempest","strider","aegis"},
    {"Titan","mender","titan","aegis","kiln","strider","arc"},
  },
  shieldRadius=215,repairRadius=230,
  radius=182,goal=480,limit=52,
}
