local moves = {}
for _,size in ipairs({1,2,3,4,5,6}) do
  moves[#moves+1] = {name="KBOT"..size, footprintX=size,footprintZ=size,
    maxSlope=38,maxWaterDepth=8,crushStrength=10,depthMod=0,slopeMod=4}
end
return moves
