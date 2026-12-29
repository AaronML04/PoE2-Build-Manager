import unittest, tempfile, zipfile
from pathlib import Path
from manager import Manager

class ManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.m=Manager(self.root/"app")
        self.m.add_group("Mercenario")
        self.m.add_group("Bruja")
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

    def test_import_duplicate_content_same_category(self):
        items=self.m.import_files("Mercenario",[self.source("a.build",b"same"),self.source("b.build",b"same")])
        self.assertEqual(len(items),1)
        self.assertEqual(self.m.last_duplicates,[("b.build","a.build")])
        self.assertEqual(len(self.m.builds("Mercenario")),1)
    def test_cross_category_duplicate_detection(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"same")])
        self.m.import_files("Bruja",[self.source("b.build",b"same")])
        self.assertEqual(self.m.library_duplicates("Mercenario","a.build"),[("Bruja","b.build")])
    def test_activation_skips_external_duplicate(self):
        external=self.game/"original.build";external.write_bytes(b"same")
        self.m.import_files("Mercenario",[self.source("a.build",b"same")])
        self.m.activate("Mercenario",["a.build"])
        self.assertEqual(self.m.last_activation_skipped,["a.build"])
        self.assertEqual(self.m.active_statuses("Mercenario"),{"a.build":"externa"})
        self.assertEqual(list(self.game.iterdir()),[external])
        self.m.deactivate()
        self.assertTrue(external.exists())
    def test_archive_existing_only_selected(self):
        a=self.game/"a.build";a.write_bytes(b"a")
        b=self.game/"b.build";b.write_bytes(b"b")
        imported,archived,folder=self.m.import_existing("Mercenario",["a.build"],archive=True)
        self.assertEqual(len(imported),1)
        self.assertEqual(archived,[folder/"a.build"])
        self.assertEqual(archived[0].read_bytes(),b"a")
        self.assertFalse(a.exists());self.assertTrue(b.exists())
        self.m.activate("Mercenario",["a.build"])
        self.assertEqual(self.m.active_statuses("Mercenario"),{"a.build":"activa"})
        self.assertEqual([p.name for p in self.m.existing_builds()],["b.build"])
    def test_existing_copy_no_archive(self):
        a=self.game/"a.build";a.write_bytes(b"a")
        self.m.import_files("Mercenario",[self.source("different.build",b"a")])
        imported,archived,folder=self.m.import_existing("Mercenario",["a.build"])
        self.assertEqual(imported,[]);self.assertEqual(archived,[]);self.assertIsNone(folder)
        self.assertTrue(a.exists())
    def test_external_import_never_removes_managed(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"a")])
        self.m.activate("Mercenario",["a.build"])
        with self.assertRaises(ValueError):
            self.m.import_existing("Mercenario",["Mercenario - a.build"],archive=True)
        self.assertEqual(self.m.active_count(),1)
    def test_nested_rename_move_backup(self):
        child=self.m.add_group("Granadas","Mercenario")
        grandchild=self.m.add_group("Campaña",child)
        self.m.import_files(grandchild,[self.source("a.build",b"a")])
        self.m.activate(grandchild,["a.build"])
        self.assertTrue((self.game/"Mercenario - Granadas - Campaña - a.build").exists())
        renamed=self.m.rename_group(child,"Explosivos")
        self.assertEqual(renamed,"Mercenario/Explosivos")
        new=renamed+"/Campaña"
        self.assertEqual(self.m.active_statuses(new),{"a.build":"activa"})
        self.m.move_build(new,"a.build","Bruja")
        self.assertEqual(self.m.active_statuses("Bruja"),{"a.build":"activa"})
        record=next(iter(self.m._manifest().values()))
        self.assertEqual(record["group"],"Bruja")
        self.m.rename("Bruja","a.build","b")
        self.assertEqual(record["source"],"b.build")
        self.m.move_build("Bruja","b.build",new)
        dest=self.root/"nested.zip";self.m.backup(dest)
        with zipfile.ZipFile(dest) as z:self.assertEqual(z.read(new+"/b.build"),b"a")
    def test_remove_category_preserves_and_does_not_recreate(self):
        child=self.m.add_group("Granadas","Mercenario")
        self.m.import_files(child,[self.source("a.build",b"a")])
        trash=self.m.remove_group("Mercenario")
        self.assertEqual((trash/"Granadas"/"a.build").read_bytes(),b"a")
        restarted=Manager(self.m.base)
        self.assertNotIn("Mercenario",restarted.groups())
    def test_v1_migration_preserves_config_and_active(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"a")])
        self.m.activate("Mercenario",["a.build"])
        self.m.state.pop("schema",None);self.m.save()
        old_state=dict(self.m.state)
        restarted=Manager(self.m.base)
        self.assertEqual(restarted.state["schema"],3)
        self.assertEqual(restarted.state["managed"],old_state["managed"])
        self.assertEqual(restarted.game,self.game)
        self.assertEqual(restarted.build("Mercenario","a.build").read_bytes(),b"a")
        self.assertEqual(restarted.active_count(),1)
    def test_move_identical_target_refused(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"a")])
        self.m.import_files("Bruja",[self.source("b.build",b"a")])
        with self.assertRaises(ValueError):self.m.move_build("Mercenario","a.build","Bruja")
        self.assertTrue(self.m.build("Mercenario","a.build").exists())
    def test_activation_deduplicates_old_library_copies(self):
        folder=self.m.group_path("Mercenario")
        (folder/"a.build").write_bytes(b"same")
        (folder/"b.build").write_bytes(b"same")
        self.m.activate("Mercenario",["a.build","b.build"])
        self.assertEqual(self.m.active_count(),1)
        self.assertEqual(self.m.last_activation_skipped,["b.build"])
        self.assertEqual(len(self.m.builds("Mercenario")),2)

    def test_new_install_starts_empty(self):
        new=Manager(self.root/"fresh")
        self.assertEqual(new.groups(),[])
        self.assertEqual(Manager(new.base).groups(),[])
    def test_empty_legacy_defaults_removed_once(self):
        self.m.add_group("Guerrero")
        self.m.add_group("Mi personaje")
        self.m.import_files("Mercenario",[self.source("a.build",b"a")])
        self.m.state["schema"]=2;self.m.save()
        migrated=Manager(self.m.base)
        self.assertNotIn("Bruja",migrated.groups())
        self.assertNotIn("Guerrero",migrated.groups())
        self.assertIn("Mi personaje",migrated.groups())
        self.assertEqual(migrated.build("Mercenario","a.build").read_bytes(),b"a")
        migrated.add_group("Bruja")
        self.assertIn("Bruja",Manager(self.m.base).groups())
    def test_last_group_can_be_removed(self):
        self.m.remove_group("Bruja")
        self.m.import_files("Mercenario",[self.source("a.build",b"a")])
        trash=self.m.remove_group("Mercenario")
        self.assertEqual(self.m.groups(),[])
        self.assertEqual((trash/"a.build").read_bytes(),b"a")
        self.assertEqual(Manager(self.m.base).groups(),[])
    def test_migration_preserves_subgroups_and_non_build_files(self):
        child=self.m.add_group("Subbuild","Mercenario")
        (self.m.group_path("Bruja")/"notes.txt").write_text("notes")
        self.m.state["schema"]=2;self.m.save()
        migrated=Manager(self.m.base)
        self.assertIn(child,migrated.groups())
        self.assertIn("Bruja",migrated.groups())
        self.assertEqual((migrated.group_path("Bruja")/"notes.txt").read_text(),"notes")
    def test_invalid_nested_path(self):
        with self.assertRaises(ValueError):self.m.group_path("Mercenario/../Bruja")
        with self.assertRaises(ValueError):self.m.add_group("x","Mercenario/../Bruja")

if __name__=="__main__":unittest.main()
