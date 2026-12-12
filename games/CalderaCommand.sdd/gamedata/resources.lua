-- The current Recoil bitmaps archive ships TGA decals.
local fx={}
for _,name in ipairs({"circularthingy","laserend","laserfalloff","randdots",
  "smoketrail","wake","flare","explo","explofade","flame","muzzleside","muzzlefront"}) do
  fx[name]=name..".tga"
end
for _,name in ipairs({"nova","aura","jet","discharge","streak","shard","vortex","fireball"}) do
  fx["ion"..name]="caldera/"..name..".png"
end
fx.heatcloud="explo.tga"
fx.largebeam="largelaserfalloff.tga"
local smoke={}
for i=0,11 do smoke[i+1]=string.format("smoke/smoke%02d.tga",i) end
return {graphics={
  maps={detailtex="detailtex2.bmp",watertex="ocean.jpg"},
  groundfx={groundflash="groundflash.tga",groundring="groundring.tga",seismic="circles.tga",
            ionpressure="caldera/pressure.png"},
  projectiletextures=fx,smoke=smoke,
  -- Recoil reads the packed red/green scar channels of these CC0 BAR bitmaps.
  scars={"scars/scar1.bmp","scars/scar2.bmp","scars/scar3.bmp",
         "scars/scar4.bmp","scars/scar5.bmp","scars/scar6.bmp"},
}}
