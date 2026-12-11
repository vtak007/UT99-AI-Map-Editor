"""python -m unittest  (run from the project root)

Tests that need the UT99 install or specific maps skip themselves when those are absent.
All outputs go to a temporary folder; no installed map or original is ever written.
"""
import tempfile
import unittest
from pathlib import Path

from ut99map import audit, config, edits, logscan, safety, ucc
from ut99map.t3d import T3D
from ut99map.unrpkg import read_package

STOCK = config.UT_ROOT / "Maps" / "DM-Deck16][.unr"
RADIKUS = config.UT_ROOT / "Maps" / "DM-Radikus.unr"
ESCALATE = config.ORIGINALS_DIR / "DM-Escalate-v3.unr"

SAMPLE = (
    "Begin Map\r\n"
    "Begin Actor Class=LevelInfo Name=LevelInfo0\r\n"
    "     Title=\"Sample\"\r\n"
    "End Actor\r\n"
    "Begin Actor Class=Razorjack Name=Razorjack0\r\n"
    "     PickupMessage=\"You got the Razorjack\"\r\n"
    "     Tag=\"Razorjack\"\r\n"
    "     Location=(X=10.000000,Y=-20.000000,Z=30.000000)\r\n"
    "End Actor\r\n"
    "Begin Actor Class=WeaponPowerUp Name=WeaponPowerUp0\r\n"
    "     Location=(X=0.000000,Y=0.000000,Z=0.000000)\r\n"
    "End Actor\r\n"
    "Begin Actor Class=Trigger Name=Trigger0\r\n"
    "     Event=\"door1\"\r\n"
    "End Actor\r\n"
    "Begin Actor Class=Brush Name=Brush0\r\n"
    "    Begin Brush Name=Brush\r\n"
    "       Begin PolyList\r\n"
    "          Begin Polygon\r\n"
    "             Vertex   +00001.000000,+00002.000000,+00003.000500\r\n"
    "          End Polygon\r\n"
    "       End PolyList\r\n"
    "    End Brush\r\n"
    "End Actor\r\n"
    "End Map\r\n"
)


class Tmp(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()


class T3DTests(Tmp):
    def test_roundtrip_sample(self):
        self.assertEqual(T3D.parse(SAMPLE).text(), SAMPLE)

    def test_actor_views(self):
        doc = T3D.parse(SAMPLE)
        rj = doc.actors()[1]
        self.assertEqual((rj.cls, rj.name), ("Razorjack", "Razorjack0"))
        self.assertEqual(rj.vector(), (10.0, -20.0, 30.0))
        self.assertEqual(rj.get("Tag"), "Razorjack")

    @unittest.skipUnless(STOCK.exists() and config.UCC_EXE.exists(), "needs UT install")
    def test_roundtrip_stock_export(self):
        t3d, warns = ucc.export_t3d(STOCK, self.tmp)
        raw = t3d.read_bytes()
        doc = T3D.load(t3d)
        self.assertEqual(doc.text().encode("latin-1"), raw)
        self.assertGreater(sum(a.cls == "PathNode" for a in doc.actors()), 100)


class EditTests(Tmp):
    def test_remap(self):
        src = self.tmp / "in.t3d"
        src.write_bytes(SAMPLE.encode("latin-1"))
        r = edits.remap_t3d(src, self.tmp / "out.t3d")
        doc = T3D.load(r["output"])
        classes = [a.cls for a in doc.actors()]
        self.assertIn("Ripper", classes)
        self.assertNotIn("Razorjack", classes)
        self.assertNotIn("WeaponPowerUp", classes)
        rip = next(a for a in doc.actors() if a.cls == "Ripper")
        self.assertEqual(rip.get("Tag"), "Ripper")
        self.assertIsNone(rip.get("PickupMessage"))
        self.assertEqual(rip.vector(), (10.0, -20.0, 30.0))

    def test_audit_custom_event_source(self):
        text = SAMPLE.replace('Event=\"door1\"', 'OutEventEx(2)=\"door1\"')
        text = text.replace("End Map", "Begin Actor Class=Mover Name=Mover0\r\n     Tag=\"door1\"\r\n"
                            "     InitialState=TriggerOpenTimed\r\nEnd Actor\r\nEnd Map")
        src = self.tmp / "ev.t3d"
        src.write_bytes(text.encode("latin-1"))
        r = audit.audit_t3d(src)
        self.assertFalse(r["movers"][0]["orphan_trigger"])
        self.assertEqual(r["broken_events"], [])

    def test_gen_and_append(self):
        text = edits.gen_actors([("PathNode", (1, 2, 3), {}), ("PlayerStart", (4, 5, 6), {})])
        frag = T3D.parse(text)
        self.assertEqual([a.cls for a in frag.actors()], ["PathNode", "PlayerStart"])
        src = self.tmp / "in.t3d"
        src.write_bytes(SAMPLE.encode("latin-1"))
        r = edits.append_actors(src, self.tmp / "out.t3d", text)
        self.assertEqual(r["added"], 2)

    @unittest.skipUnless(RADIKUS.exists(), "needs DM-Radikus.unr")
    def test_fix_imports_radikus(self):
        before = audit.deps(RADIKUS)
        self.assertTrue(any(m["package"] == "UnrealI" for m in before["misplaced_classes"]))
        out = self.tmp / "DM-Radikus-Test.unr"
        r = edits.fix_class_imports(RADIKUS, out)
        self.assertTrue(r["moved"])
        after = audit.deps(out)
        self.assertEqual(after["misplaced_classes"], [])
        self.assertNotEqual(after["guid"], before["guid"])
        self.assertEqual(len(read_package(out).exports), len(read_package(RADIKUS).exports))


class PackageTests(unittest.TestCase):
    @unittest.skipUnless(STOCK.exists(), "needs UT install")
    def test_stock_deps_clean(self):
        r = audit.deps(STOCK)
        self.assertEqual(r["missing"], [])
        self.assertEqual(r["misplaced_classes"], [])
        self.assertEqual(r["foreign_properties"], [])

    @unittest.skipUnless(ESCALATE.exists(), "needs DM-Escalate-v3.unr")
    def test_escalate_inventory(self):
        rows = {c: n for p, c, n in audit.inventory(ESCALATE)}
        self.assertEqual(rows.get("PathNode", 0), 0)
        self.assertEqual(rows["PlayerStart"], 10)
        self.assertIn("ForceField", audit.deps(ESCALATE)["unreal1_inventory"])


class SafetyTests(Tmp):
    def test_same_name_refused(self):
        with self.assertRaises(safety.UnsafeOutput):
            safety.check_output(self.tmp / "DM-Foo.unr", self.tmp / "sub" / "DM-Foo.unr")

    def test_originals_refused(self):
        with self.assertRaises(safety.UnsafeOutput):
            safety.check_output(config.ORIGINALS_DIR / "x.t3d")

    @unittest.skipUnless(STOCK.exists(), "needs UT install")
    def test_installed_name_refused(self):
        with self.assertRaises(safety.UnsafeOutput):
            safety.check_output(self.tmp / STOCK.name)

    def test_new_name_ok(self):
        safety.check_output(self.tmp / "DM-Foo-FMJ.unr", self.tmp / "DM-Foo.unr")


class LogscanTests(unittest.TestCase):
    def test_classify(self):
        c = logscan.classify
        self.assertEqual(c('Failed to load "BossSkins_BlackXan": Can\'t find file for package "BossSkins_BlackXan"..'), "F")
        self.assertEqual(c('Can\'t find file for package "MyTex"', map_deps={"mytex"}), "A")
        self.assertEqual(c("Property TextureMaterial of Class Engine.Texture not found"), "B")
        self.assertEqual(c("Skipping 1 bytes of type 1"), "B")
        self.assertEqual(c("Mover DM-CyberSpace.Mover6 uses an outer bounding box of"), "C")
        self.assertEqual(c("Missing2 Class Class UnrealI.Health"), "D")
        self.assertEqual(c("DMMutator DM-Radikus.DMMutator1 (Function Engine.Mutator.ReplaceWith:01B2) Accessed None 'A'"), "D")
        self.assertEqual(c("ULevel::MultiLineCheck try trace for NaN vector: (X=1,Y=2,Z=3) -> (X=-nan(ind))"), "F")
        self.assertEqual(c("DeathMatchPlus DM-Peak.DeathMatchPlus1 (Function Botpack.DeathMatchPlus.GetRules:0155) Accessed array 'Skills' out of bounds (8/8)"), "F")
        self.assertEqual(c("bbPlayer DM-Peak.bbPlayer3 (Function InstaGibPlus.bbPlayer.Died:0123) Accessed None 'Weapon'"), "E")


if __name__ == "__main__":
    unittest.main()
