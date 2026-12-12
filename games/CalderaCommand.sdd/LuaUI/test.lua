function GameSetup() return true,true end
function GameFrame(f)
  if f==1 then Spring.SendCommands('setspeed 60') end
  if f>54000 then
    Spring.Echo("CALDERA TEST TIMEOUT")
    Spring.SendCommands("quitforce")
  end
end
function GameOver()
  Spring.Echo("CALDERA TEST COMPLETE")
  Spring.SendCommands("quitforce")
end
