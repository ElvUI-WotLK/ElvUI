from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime
class HealthGeometryTests(unittest.TestCase):
 def test_partial_profile_uses_type_defaults_without_mutating_profile(self):
  l=self.runtime();l.execute("NP:Configure_HealthBarScale(frame,1.5,true);assert(frame.Health.w==180 and frame.Health.h==12);assert(NP.db.units.ENEMY_NPC.health.width==nil)")
 def test_animated_and_direct_paths_share_validated_dimensions(self):
  l=self.runtime();l.execute("NP:Configure_HealthBarScale(frame,2,false);assert(frame.Health.scale.width.value==240 and frame.Health.scale.height.value==16 and frame.Health.scale.stopped and frame.Health.scale.played)")
 def test_invalid_type_scale_or_product_never_reaches_native_geometry(self):
  l=self.runtime();l.execute("NP:Configure_HealthBarScale(frame,1,true);for _,v in ipairs({0,-1,math.huge,100001})do assert(NP:Configure_HealthBarScale(frame,v,true)==false);assert(frame.Health.w==120)end;assert(NP:Configure_HealthBarScale(frame,0/0,false)==false);frame.UnitType='UNKNOWN';assert(NP:Configure_HealthBarScale(frame,1,true)==false);assert(frame.Health.w==120)")
 def runtime(self):
  l=LuaRuntime();l.execute("NP={db={units={ENEMY_NPC={health={height=8}}}}};P={nameplates={units={ENEMY_NPC={health={width=120,height=10}}}}};local function delta()return {SetChange=function(s,v)s.value=v end}end;frame={UnitType='ENEMY_NPC',Health={SetWidth=function(s,v)s.w=v end,SetHeight=function(s,v)s.h=v end,scale={IsPlaying=function()return true end,Stop=function(s)s.stopped=true end,Play=function(s)s.played=true end,width=delta(),height=delta()}}}")
  s=(Path(__file__).resolve().parents[1]/'ElvUI/Modules/Nameplates/Elements/HealthBar.lua').read_text('utf-8-sig');a=s.index('local function geometryNumber(')if 'local function geometryNumber('in s else s.index('function NP:Configure_HealthBarScale(');b=s.index('\nfunction NP:Configure_HealthBar(',a);l.execute(s[a:b]);return l
if __name__=='__main__':unittest.main()
