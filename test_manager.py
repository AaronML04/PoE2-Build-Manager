import unittest, tempfile, zipfile
from pathlib import Path
from manager import Manager

class ManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.m=Manager(self.root/"app")
        self.game=self.root/"BuildPlanner"; self.game.mkdir()
        self.m.set_game(self.game)
    def tearDown(self):
        self.temp.cleanup()
    def source(self,name,data):
        p=self.root/name;p.write_bytes(data);return p
    def test_import_and_switch(self):
        self.m.import_files("Mercenario",[self.source("Granadas.build",b"grenades")])
        self.m.import_files("Bruja",[self.source("Minions.build",b"minions")])
        foreign=self.game/"original.build";foreign.write_bytes(b"foreign")
        self.m.activate("Mercenario",["Granadas.build"])
        self.assertEqual(self.m.active_count(),1)
        self.m.activate("Bruja",["Minions.build"])
        self.assertEqual({p.name for p in self.game.iterdir()},{"original.build","Bruja - Minions.build"})
        self.assertEqual(foreign.read_bytes(),b"foreign")
        self.assertTrue(self.m.build("Mercenario","Granadas.build").exists())
    def test_modified_managed_copy_preserved(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"original")])
        self.m.activate("Mercenario",["a.build"])
        p=self.game/"Mercenario - a.build";p.write_bytes(b"modified")
        self.assertEqual(self.m.deactivate(),[p.name])
        self.assertEqual(p.read_bytes(),b"modified")
    def test_collision_and_persist(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"original")])
        foreign=self.game/"Mercenario - a.build";foreign.write_bytes(b"foreign")
        self.m.activate("Mercenario",["a.build"])
        restarted=Manager(self.m.base)
        self.assertEqual(restarted.active_count(),1)
        restarted.deactivate()
        self.assertEqual(foreign.read_bytes(),b"foreign")
        self.assertEqual(list(self.game.iterdir()),[foreign])
    def test_zip_nested_and_traversal(self):
        path=self.root/"pack.zip"
        with zipfile.ZipFile(path,"w") as z:
            z.writestr("../../../escape.build",b"one")
            z.writestr("group/escape.build",b"two")
            z.writestr("ignored.exe",b"ignored")
        paths=self.m.import_files("Mercenario",[path])
        self.assertEqual([p.name for p in paths],["escape.build","escape (2).build"])
        self.assertTrue(all(p.parent==self.m.library/"Mercenario" for p in paths))
        self.assertFalse((self.root/"escape.build").exists())
        self.assertEqual([p.read_bytes() for p in paths],[b"one",b"two"])
    def test_rename_trash_backup(self):
        self.m.add_group("Aaron")
        self.m.import_files("Aaron",[self.source("a.build",b"data")])
        self.m.rename("Aaron","a.build","Campaña")
        dest=self.root/"backup.zip";self.m.backup(dest)
        with zipfile.ZipFile(dest) as z:self.assertEqual(z.read("Aaron/Campaña.build"),b"data")
        self.m.remove("Aaron","Campaña.build")
        self.assertEqual(self.m.builds("Aaron"),[])
        self.assertEqual((self.m.base/"Papelera"/"Campaña.build").read_bytes(),b"data")
    def test_invalid_names_and_path(self):
        for name in ("..","NUL","abc/def","test."):
            with self.assertRaises(ValueError):self.m.add_group(name)
        with self.assertRaises(ValueError):self.m.set_game(self.root)
    def test_multiple_selected(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"a"),self.source("b.build",b"b")])
        self.m.activate("Mercenario",["a.build","b.build"])
        self.assertEqual(self.m.active_count(),2)
        self.m.deactivate()
        self.assertEqual(list(self.game.iterdir()),[])

if __name__=="__main__":unittest.main()
