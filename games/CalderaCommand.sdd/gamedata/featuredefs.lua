local defs = {}
for _,name in ipairs({'pine','basalt'}) do
  defs[name]={description=name,object=name..'.s3o',blocking=false,
    footprintX=1,footprintZ=1,damage=90,reclaimable=false,destructable=true,
    upright=name=='pine',drawType=0,smokeTime=0}
end
return defs
