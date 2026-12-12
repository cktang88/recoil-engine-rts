local function breakup(effect,volume)
    return {name="Collapse",weapontype="Cannon",damage={default=0},
        areaofeffect=68,edgeeffectiveness=0,cratermult=0,impulsefactor=0,
        explosiongenerator="custom:"..effect,soundhit="blast.wav",soundhitvolume=volume}
end
return {
  breakup=breakup("breakup",2.2),
  collapse=breakup("rupture",4),
  catastrophe=breakup("catastrophe",6),
}
