import unittest, tempfile, zipfile, json, os, base64, time, struct
from unittest.mock import patch
import subprocess
from pathlib import Path
from manager import (Manager, filter_files, read_build, build_levels, build_guide, safe_guide_url, build_entries, PROGRESS_STAGES,
                     UPDATE_FILES, UPDATE_REF, UPDATE_REPO, check_update, install_update_files, installed_revision,
                     clean_generated_files, encode_cover, validate_cover, skill_icon_key, progress_fraction, uninstall_app,
                     update_command, perform_update, UPDATE_STEPS)

class ManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        # Windows may return an 8.3 alias for TEMP (e.g. RUNNER~1).
        # Match the canonical paths used by Manager and uninstall_app.
        self.root=Path(self.temp.name).resolve()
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
        self.assertEqual(restarted.state["schema"],6)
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

    def test_reset_library_and_all_game_builds_with_backup(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"a")])
        self.m.activate("Mercenario",["a.build"])
        (self.game/"external.build").write_bytes(b"external")
        (self.game/"notes.txt").write_bytes(b"keep")
        backup,removed=self.m.reset_library(archive_external=True)
        self.assertEqual(self.m.groups(),[])
        self.assertEqual(self.m.active_count(),0)
        self.assertEqual(set(removed),{"Mercenario - a.build","external.build"})
        self.assertEqual((backup/"Biblioteca"/"Mercenario"/"a.build").read_bytes(),b"a")
        self.assertEqual((backup/"BuildPlanner"/"external.build").read_bytes(),b"external")
        self.assertEqual((self.game/"notes.txt").read_bytes(),b"keep")
        self.assertTrue((backup/"config.json").exists())
        self.assertEqual(Manager(self.m.base).groups(),[])
    def test_reset_without_external_leaves_foreign_files(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"a")])
        self.m.activate("Mercenario",["a.build"])
        external=self.game/"external.build";external.write_bytes(b"external")
        modified=self.game/"Mercenario - a.build";modified.write_bytes(b"modified")
        backup,removed=self.m.reset_library()
        self.assertEqual(self.m.groups(),[])
        self.assertEqual(removed,[])
        self.assertEqual(external.read_bytes(),b"external")
        self.assertEqual(modified.read_bytes(),b"modified")
        self.assertEqual((backup/"Biblioteca"/"Mercenario"/"a.build").read_bytes(),b"a")
    def test_reset_rejects_wrong_game_directory(self):
        self.m.state["game"]=str(self.root)
        with self.assertRaises(ValueError):self.m.reset_library(True)
        self.assertIn("Mercenario",self.m.groups())

    def test_favorites_persist_and_follow_group_rename(self):
        nested=self.m.add_group("Granadas","Mercenario")
        self.assertTrue(self.m.toggle_favorite(nested))
        self.assertTrue(self.m.toggle_favorite("Bruja"))
        self.assertEqual(Manager(self.m.base).favorites(),{nested,"Bruja"})
        self.m.rename_group("Mercenario","Aaron")
        self.assertEqual(self.m.favorites(),{"Aaron/Granadas","Bruja"})
        self.m.remove_group("Aaron")
        self.assertEqual(self.m.favorites(),{"Bruja"})
        self.assertFalse(self.m.toggle_favorite("Bruja"))
        self.assertEqual(self.m.favorites(),set())
    def test_search_builds_case_and_accent_insensitive(self):
        child=self.m.add_group("Explosión","Mercenario")
        leaf=self.m.add_group("Campaña",child)
        self.m.toggle_favorite(leaf)
        self.assertEqual(self.m.filtered_groups("CAMPANA"),["Mercenario",child,leaf])
        self.assertEqual(self.m.filtered_groups("",True),["Mercenario",child,leaf])
        self.assertEqual(self.m.filtered_groups("Bruja",True),[])
    def test_file_filters(self):
        names=["Acto 1.build","Explosión.build","Endgame.build"]
        statuses={names[0]:"activa",names[1]:"externa",names[2]:""}
        self.assertEqual(filter_files(names,statuses,"explosion"),[names[1]])
        self.assertEqual(filter_files(names,statuses,"","activa"),[names[0]])
        self.assertEqual(filter_files(names,statuses,"","externa"),[names[1]])
        self.assertEqual(filter_files(names,statuses,"","inactive"),[names[2]])
        self.assertEqual(filter_files(names,statuses,"", "all"),names)
    def test_preferences_persist(self):
        self.m.set_preference("language","en")
        self.m.set_preference("view","list")
        restarted=Manager(self.m.base)
        self.assertEqual(restarted.preference("language","es"),"en")
        self.assertEqual(restarted.preference("view","cards"),"list")
    def test_reset_clears_favorites_not_preferences(self):
        self.m.toggle_favorite("Mercenario")
        self.m.set_preference("language","en")
        self.m.reset_library()
        self.assertEqual(self.m.favorites(),set())
        self.assertEqual(self.m.state["favorites"],[])
        self.assertEqual(self.m.preference("language","es"),"en")
    def test_invalid_nested_path(self):
        with self.assertRaises(ValueError):self.m.group_path("Mercenario/../Bruja")
        with self.assertRaises(ValueError):self.m.add_group("x","Mercenario/../Bruja")

    def test_read_build_preserves_original(self):
        data={"name":"Test","author":"A","description":"Example","ascendancy":"Mercenary1",
              "link":"https://mobalytics.gg/poe-2/builds/example",
              "skills":[{"id":"test","level_interval":[1,12],"support_skills":[{"id":"support","level_interval":5}]}],
              "passives":["node",{"id":"other","level_interval":[12,30]}],
              "inventory_slots":[{"inventory_id":"Weapon1","level_interval":[40,100]}]}
        raw=json.dumps(data).encode("utf-8-sig")
        self.m.import_files("Mercenario",[self.source("test.build",raw)])
        p=self.m.build("Mercenario","test.build")
        self.assertEqual(read_build(p),data)
        self.assertEqual(build_levels(data),[1,5,12,30,40,100])
        self.assertEqual(build_guide(data),data["link"])
        self.assertEqual(build_entries(data,"passives"),data["passives"])
        self.assertEqual(p.read_bytes(),raw)

    def test_unsupported_format(self):
        for raw in (b"not-json",b"[]",b"{}",b'{"name":5}'):
            with self.assertRaises(ValueError):read_build(self.source("bad.build",raw))
        self.assertEqual(build_levels({"skills":"invalid","passives":[{"level_interval":[-1,True,101,"x",7]}]}),[7])

    def test_safe_guide(self):
        for url in ("file:///C:/test","javascript:alert(1)","https://","https://user:pass@example.com","https://example.com:bad","https://example.com/a b","https://example.com\\evil"):
            self.assertEqual(safe_guide_url(url),"")
        self.assertEqual(safe_guide_url(" https://maxroll.gg/poe2/ "),"https://maxroll.gg/poe2/")
        self.assertEqual(build_guide({"link":"javascript:x","url":"https://example.com"}),"https://example.com")
        with self.assertRaises(ValueError):self.m.save_profile("Mercenario",guide="file:///test")
        self.assertEqual(self.m.profile("Mercenario")["guide"],"")

    def test_profile_lifecycle(self):
        child=self.m.add_group("Granadas","Mercenario")
        self.m.save_profile(child,"Notas","https://mobalytics.gg/poe-2",["Fuego","fuego","Granadas"],"crossbow",["act1","act4","invalid"])
        again=Manager(self.m.base)
        self.assertEqual(again.profile(child),{"notes":"Notas","guide":"https://mobalytics.gg/poe-2","tags":["Fuego","Granadas"],"icon":"crossbow","progress":["act1","act4"],"cover":""})
        again.rename_group("Mercenario","Merc")
        self.assertEqual(again.profile("Merc/Granadas")["notes"],"Notas")
        self.assertEqual(again.filtered_groups("fuego"),["Merc","Merc/Granadas"])
        again.remove_group("Merc")
        self.assertEqual(again.state["build_metadata"],{})

    def test_profile_sort_and_backup(self):
        child=self.m.add_group("Child","Mercenario")
        self.m.save_profile("Mercenario",progress=PROGRESS_STAGES,notes="My note")
        self.m.save_profile(child,progress=["act1"])
        self.assertEqual(self.m.filtered_groups(sort="progress"),["Mercenario",child,"Bruja"])
        os.utime(self.m.group_path("Bruja"),(2000000000,2000000000))
        self.assertEqual(self.m.filtered_groups(sort="recent")[0],"Bruja")
        dest=self.m.backup(self.root/"backup-profile.zip")
        with zipfile.ZipFile(dest) as z:
            self.assertEqual(json.loads(z.read("_manager_metadata.json"))["build_metadata"]["Mercenario"]["notes"],"My note")
        backup,_=self.m.reset_library()
        self.assertEqual(self.m.state["build_metadata"],{})
        self.assertEqual(json.loads((backup/"config.json").read_text())["build_metadata"]["Mercenario"]["notes"],"My note")

    def test_profile_cover_and_progress(self):
        raw=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0p8AAAAASUVORK5CYII=")
        cover=encode_cover(raw)
        self.m.save_profile("Mercenario",progress=["act1","act2","act1"],cover=cover)
        again=Manager(self.m.base)
        self.assertEqual(again.profile("Mercenario")["cover"],cover)
        self.assertAlmostEqual(progress_fraction(again.profile("Mercenario")["progress"]),2/6)
        self.assertEqual(progress_fraction(["act1","act1","bogus"]),1/6)
        again.save_profile("Mercenario",notes="Keep cover")
        self.assertEqual(again.profile("Mercenario")["cover"],cover)
        again.save_profile("Mercenario",cover="")
        self.assertEqual(again.profile("Mercenario")["cover"],"")
        with self.assertRaises(ValueError):encode_cover(b"not png")
        with self.assertRaises(ValueError):validate_cover("arbitrary")
        with self.assertRaises(ValueError):encode_cover(raw[:16]+struct.pack(">II",9999,9999)+raw[24:])

    def test_recent_use_persists_and_follows_group(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"a")])
        self.m.import_files("Bruja",[self.source("b.build",b"b")])
        with patch("manager.time.time",return_value=100):self.m.activate("Bruja",["b.build"])
        with patch("manager.time.time",return_value=200):self.m.activate("Mercenario",["a.build"])
        again=Manager(self.m.base)
        self.assertEqual(again.filtered_groups(sort="used"),["Mercenario","Bruja"])
        self.assertEqual(again.recent_groups()["Mercenario"],200)
        again.rename_group("Mercenario","Granadas")
        self.assertEqual(again.recent_groups()["Granadas"],200)
        again.remove_group("Granadas")
        self.assertNotIn("Granadas",again.recent_groups())
        again.reset_library()
        self.assertEqual(again.recent_groups(),{})

    def test_cleanup_only_verified_duplicate_archives(self):
        self.m.import_files("Mercenario",[self.source("a.build",b"duplicate")])
        trash=self.m.base/"Papelera";trash.mkdir()
        (trash/"old.build").write_bytes(b"duplicate")
        (trash/"unique.build").write_bytes(b"unique")
        archive=self.m.base/"Respaldo BuildPlanner"/"snapshot";archive.mkdir(parents=True)
        (archive/"copy.build").write_bytes(b"duplicate")
        (archive/"other.txt").write_bytes(b"notes")
        reset=self.m.base/"Restablecimientos"/"snapshot";reset.mkdir(parents=True)
        (reset/"saved.build").write_bytes(b"duplicate")
        (reset/"config.json").write_text("{}")
        removed,size=self.m.clean_redundant_archives()
        self.assertEqual(set(removed),{trash/"old.build",archive/"copy.build"})
        self.assertEqual(size,2*len(b"duplicate"))
        self.assertTrue((trash/"unique.build").exists())
        self.assertTrue((archive/"other.txt").exists())
        self.assertTrue((reset/"saved.build").exists())
        self.assertEqual(self.m.build("Mercenario","a.build").read_bytes(),b"duplicate")

    def test_skill_emblem_categories(self):
        self.assertEqual(skill_icon_key("Metadata/Items/Gems/SkillGemOilGrenade"),"crossbow")
        self.assertEqual(skill_icon_key("SkillGemSpark"),"staff")
        self.assertEqual(skill_icon_key("opaque-id"),"rune")


class CleanupTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name).resolve()
        self.target=self.root/"app";self.target.mkdir()
        self.tmp=self.root/"temp";self.tmp.mkdir()
        for name in ("PoE2BuildManager.exe","manager.py","app.pyw"):(self.target/name).write_bytes(b"original")
        self.now=time.time()
    def tearDown(self):self.temp.cleanup()
    def test_clean_generated_only(self):
        env=self.target/".buildenv";(env/"Scripts").mkdir(parents=True)
        (env/"pyvenv.cfg").write_text("home = C:/Python")
        (env/"Scripts/pyinstaller.exe").write_bytes(b"tool")
        build=self.target/"build"/"PoE2BuildManager";build.mkdir(parents=True)
        (build/"Analysis-00.toc").write_bytes(b"generated")
        (self.target/"build"/"user.txt").write_bytes(b"user")
        (self.target/"PoE2BuildManager.spec").write_text("Analysis('app.pyw') # PoE2BuildManager")
        cache=self.target/"__pycache__";cache.mkdir()
        (cache/"manager.cpython-314.pyc").write_bytes(b"cache")
        (cache/"user.cpython-314.pyc").write_bytes(b"user")
        (self.target/"config.json").write_text("{}")
        recovery=self.target/".poe-update-recovery";recovery.mkdir()
        (recovery/"old.exe").write_bytes(b"old")
        unknown=self.tmp/"PoE2Update-unrelated";unknown.mkdir()
        active=self.tmp/"PoE2Compiler-active";active.mkdir()
        (active/".poe2-build-manager-compiler").write_text("PoE2BuildManager")
        stale=self.tmp/"PoE2Compiler-stale";stale.mkdir()
        (stale/".poe2-build-manager-compiler").write_text("PoE2BuildManager")
        os.utime(stale,(self.now-90000,)*2)
        old=self.tmp/"PoE2Update-old";(old/".git").mkdir(parents=True)
        (old/".git/config").write_text('[remote "origin"]\nurl = '+UPDATE_REPO)
        os.utime(old,(self.now-90000,)*2)
        os.utime(unknown,(self.now-90000,)*2)
        removed,size,errors=clean_generated_files(self.target,self.tmp,self.now)
        self.assertEqual(set(removed),{env,build,self.target/"PoE2BuildManager.spec",cache/"manager.cpython-314.pyc",stale,old})
        self.assertGreater(size,0);self.assertEqual(errors,[])
        for p in (self.target/"PoE2BuildManager.exe",self.target/"manager.py",self.target/"config.json",recovery,unknown,active,self.target/"build"/"user.txt",cache/"user.cpython-314.pyc"):
            self.assertTrue(p.exists(),p)

    def test_preserve_temp_with_unique_build_and_unknown_install(self):
        stage=self.tmp/"PoE2Compiler-old";stage.mkdir()
        (stage/".poe2-build-manager-compiler").write_text("PoE2BuildManager")
        (stage/"unique.build").write_bytes(b"unique")
        os.utime(stage,(self.now-90000,)*2)
        self.assertEqual(clean_generated_files(self.target,self.tmp,self.now)[0],[])
        self.assertTrue(stage.exists())
        (self.target/"PoE2BuildManager.exe").unlink()
        (self.target/"PoE2BuildManager.spec").write_text("Analysis('app.pyw') # PoE2BuildManager")
        self.assertEqual(clean_generated_files(self.target,self.tmp,self.now)[0],[])
        self.assertTrue((self.target/"PoE2BuildManager.spec").exists())

    def test_skip_linked_artifacts(self):
        env=self.target/".buildenv";(env/"Scripts").mkdir(parents=True)
        (env/"pyvenv.cfg").write_text("home = C:/Python")
        (env/"Scripts/pyinstaller.exe").write_bytes(b"tool")
        outside=self.root/"other";outside.mkdir();(outside/"personal.txt").write_text("keep")
        try:(env/"unsafe").symlink_to(outside,target_is_directory=True)
        except (OSError,NotImplementedError):self.skipTest("symlinks unavailable")
        self.assertEqual(clean_generated_files(self.target,self.tmp,self.now)[0],[])
        self.assertTrue((outside/"personal.txt").exists())

class UninstallTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name).resolve()
        self.target=self.root/"installed";self.target.mkdir()
        self.base=self.root/"PoE2BuildManager"
        self.m=Manager(self.base)
        self.game=self.root/"BuildPlanner";self.game.mkdir()
        self.m.set_game(self.game);self.m.add_group("Build")
        source=self.root/"source.build";source.write_bytes(b"owned")
        self.m.import_files("Build",[source]);self.m.activate("Build",["source.build"])
        self.owned=next(self.game.glob("*.build"))
        self.external=self.game/"external.build";self.external.write_bytes(b"external")
        (self.base/"Papelera").mkdir();(self.base/"Papelera"/"unique.build").write_bytes(b"unique")
        for name in UPDATE_FILES:(self.target/name).write_bytes(b"app")
        (self.target/".installed-revision").write_text("a"*40)
        self.tmp=self.root/"temp";self.tmp.mkdir()
    def tearDown(self):self.temp.cleanup()

    def test_uninstall_removes_only_app_and_owned_game_copies(self):
        other=self.target/"personal.txt";other.write_text("keep")
        export=self.target/"my-backup.zip";export.write_bytes(b"zip")
        removed,preserved,errors=uninstall_app(self.target,self.base,self.tmp)
        self.assertFalse(errors);self.assertFalse(preserved)
        self.assertFalse(self.base.exists())
        self.assertFalse(self.owned.exists())
        self.assertTrue(self.external.exists())
        self.assertTrue(other.exists());self.assertTrue(export.exists())
        self.assertFalse((self.target/"PoE2BuildManager.exe").exists())
        self.assertFalse((self.target/"manager.py").exists())
        self.assertTrue(self.game.is_dir())
        self.assertTrue(removed)

    def test_uninstall_preserves_modified_and_unrelated_paths(self):
        self.owned.write_bytes(b"modified")
        bogus=self.root/"NotBuildPlanner";bogus.mkdir()
        outside=bogus/"outside.build";outside.write_bytes(b"owned")
        from manager import fingerprint
        self.m.state["managed"][str(bogus)]={"outside.build":{"hash":fingerprint(outside)}}
        self.m.save()
        _,preserved,errors=uninstall_app(self.target,self.base,self.tmp)
        self.assertFalse(errors)
        self.assertIn(str(self.owned),preserved)
        self.assertEqual(self.owned.read_bytes(),b"modified")
        self.assertTrue(outside.exists());self.assertTrue(self.external.exists())
        self.assertFalse(self.target.exists())

    def test_uninstall_refuses_unrecognized_install(self):
        (self.target/"PoE2BuildManager.exe").unlink()
        with self.assertRaises(ValueError):uninstall_app(self.target,self.base,self.tmp)
        self.assertTrue(self.base.exists());self.assertTrue(self.owned.exists())

    def test_uninstall_refuses_linked_data(self):
        outside=self.root/"other";outside.mkdir();(outside/"personal.txt").write_text("keep")
        try:(self.base/"link").symlink_to(outside,target_is_directory=True)
        except (OSError,NotImplementedError):self.skipTest("symlinks unavailable")
        with self.assertRaises(ValueError):uninstall_app(self.target,self.base,self.tmp)
        self.assertTrue(self.base.exists());self.assertTrue((outside/"personal.txt").exists())
        self.assertTrue((self.target/"PoE2BuildManager.exe").exists())

    def test_uninstall_restores_exe_if_data_locked(self):
        real=__import__("shutil").rmtree
        def fail(path,*args,**kwargs):
            if Path(path)==self.base:raise PermissionError("locked data")
            return real(path,*args,**kwargs)
        with patch("manager.shutil.rmtree",side_effect=fail):
            _,_,errors=uninstall_app(self.target,self.base,self.tmp)
        self.assertTrue(errors)
        self.assertTrue((self.target/"PoE2BuildManager.exe").exists())
        self.assertTrue((self.target/"manager.py").exists())
        self.assertTrue(self.base.exists())

class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name).resolve()
        self.stage=self.root/"stage";self.stage.mkdir()
        self.target=self.root/"app";self.target.mkdir()
        self.old="a"*40;self.new="b"*40
        for name in UPDATE_FILES:
            (self.stage/name).write_bytes(b"new")
            (self.target/name).write_bytes(b"old")
        (self.target/".installed-revision").write_text(self.old)
        self.data=self.target/"Biblioteca";self.data.mkdir()
        (self.data/"mine.build").write_bytes(b"personal")
        (self.target/"config.json").write_bytes(b"personal config")

    def tearDown(self):
        self.temp.cleanup()

    def test_check_current_and_available(self):
        with patch("manager.shutil.which",return_value="git"), patch("subprocess.run") as run:
            run.return_value=subprocess.CompletedProcess([],0,self.old+"\t"+UPDATE_REF+"\n","")
            self.assertEqual(check_update(self.target),("current",self.old))
            self.assertEqual(run.call_args.kwargs["env"]["GIT_TERMINAL_PROMPT"],"0")
            run.return_value=subprocess.CompletedProcess([],0,self.new+"\t"+UPDATE_REF+"\n","")
            self.assertEqual(check_update(self.target),("available",self.new))
            (self.target/".installed-revision").unlink()
            self.assertEqual(check_update(self.target),("unknown",self.new))

    def test_check_failure(self):
        with patch("manager.shutil.which",return_value=None):
            self.assertEqual(check_update(self.target),("missing_git",""))
        with patch("manager.shutil.which",return_value="git"), patch("subprocess.run") as run:
            run.return_value=subprocess.CompletedProcess([],1,"","failed")
            self.assertEqual(check_update(self.target),("unavailable",""))
            run.return_value=subprocess.CompletedProcess([],0,"not-a-sha\t"+UPDATE_REF,"")
            self.assertEqual(check_update(self.target),("unavailable",""))
            run.side_effect=subprocess.TimeoutExpired("git",18)
            self.assertEqual(check_update(self.target),("unavailable",""))

    def test_install_preserves_data(self):
        install_update_files(self.stage,self.target,self.new)
        self.assertEqual(installed_revision(self.target),self.new)
        for name in UPDATE_FILES:self.assertEqual((self.target/name).read_bytes(),b"new")
        self.assertEqual((self.data/"mine.build").read_bytes(),b"personal")
        self.assertEqual((self.target/"config.json").read_bytes(),b"personal config")
        self.assertFalse(list(self.target.glob(".poe-update-*")))

    def test_rollback_restores_previous_install(self):
        replace=os.replace
        def fail_once(src,dst):
            if Path(src).parent.name=="new" and Path(dst).name=="PoE2BuildManager.exe":
                raise PermissionError("locked executable")
            return replace(src,dst)
        with patch("manager.os.replace",side_effect=fail_once):
            with self.assertRaises(PermissionError):install_update_files(self.stage,self.target,self.new)
        for name in UPDATE_FILES:self.assertEqual((self.target/name).read_bytes(),b"old")
        self.assertEqual(installed_revision(self.target),self.old)
        self.assertEqual((self.data/"mine.build").read_bytes(),b"personal")
        self.assertFalse(list(self.target.glob(".poe-update-*")))

    def test_incomplete_stage_does_not_replace(self):
        (self.stage/"PoE2BuildManager.exe").unlink()
        with self.assertRaises(ValueError):install_update_files(self.stage,self.target,self.new)
        self.assertEqual(installed_revision(self.target),self.old)
        self.assertEqual((self.target/"app.pyw").read_bytes(),b"old")

    def test_rollback_removes_previously_absent_files(self):
        (self.target/"README.md").unlink()
        replace=os.replace
        def fail_once(src,dst):
            if Path(src).parent.name=="new" and Path(dst).name==".installed-revision":
                raise PermissionError("locked marker")
            return replace(src,dst)
        with patch("manager.os.replace",side_effect=fail_once):
            with self.assertRaises(PermissionError):install_update_files(self.stage,self.target,self.new)
        self.assertFalse((self.target/"README.md").exists())
        self.assertEqual(installed_revision(self.target),self.old)
        self.assertEqual((self.target/"PoE2BuildManager.exe").read_bytes(),b"old")

class VisualUpdateTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.target=Path(self.temp.name).resolve()
        (self.target/"manager.py").write_text("# source")
        self.rev="a"*40
    def tearDown(self):self.temp.cleanup()

    def test_visual_command_captures_output_without_console(self):
        logs=[]
        with patch("subprocess.run",return_value=subprocess.CompletedProcess([],0,"compiler output","")) as run:
            self.assertEqual(update_command(["cmd.exe","/c","Crear_EXE.cmd"],10,log=logs.append),"compiler output")
        kwargs=run.call_args.kwargs
        self.assertEqual(kwargs["stdout"],subprocess.PIPE)
        self.assertEqual(kwargs["stderr"],subprocess.STDOUT)
        self.assertEqual(kwargs["creationflags"],getattr(subprocess,"CREATE_NO_WINDOW",0))
        self.assertEqual(logs,["compiler output"])

    def test_visual_command_failure_keeps_diagnostics(self):
        logs=[]
        with patch("subprocess.run",return_value=subprocess.CompletedProcess([],1,"build failed","")):
            with self.assertRaises(subprocess.CalledProcessError):
                update_command(["cmd.exe"],10,log=logs.append)
        self.assertEqual(logs,["build failed"])

    def test_progress_events_follow_real_stages_before_commit(self):
        stages=[];logs=[]
        with patch("manager.wait_for_parent"),patch("manager.shutil.which",return_value="git"),patch("manager.update_command") as command,patch("subprocess.run",return_value=subprocess.CompletedProcess([],0,self.rev+"\n","")),patch("manager.install_update_files") as install:
            perform_update(self.target,self.rev,123,stages.append,logs.append)
        self.assertEqual(stages,list(range(len(UPDATE_STEPS)+1)))
        self.assertEqual(command.call_count,3)
        self.assertEqual(command.call_args_list[0].args[0][1],"clone")
        self.assertIn("unittest",command.call_args_list[1].args[0])
        self.assertEqual(command.call_args_list[2].args[0][0],"cmd.exe")
        self.assertEqual(install.call_args.args[2],self.rev)

    def test_visual_update_rejects_changed_branch_before_tests_or_install(self):
        stages=[]
        with patch("manager.wait_for_parent"),patch("manager.shutil.which",return_value="git"),patch("manager.update_command") as command,patch("subprocess.run",return_value=subprocess.CompletedProcess([],0,"b"*40+"\n","")),patch("manager.install_update_files") as install:
            with self.assertRaises(ValueError):perform_update(self.target,self.rev,123,stages.append,lambda _:None)
        self.assertEqual(stages,[0,1]);self.assertEqual(command.call_count,1);install.assert_not_called()

    def test_failed_build_never_advances_to_install(self):
        stages=[]
        with patch("manager.wait_for_parent"),patch("manager.shutil.which",return_value="git"),patch("manager.update_command",side_effect=[None,None,subprocess.CalledProcessError(1,"build")]),patch("subprocess.run",return_value=subprocess.CompletedProcess([],0,self.rev+"\n","")),patch("manager.install_update_files") as install:
            with self.assertRaises(subprocess.CalledProcessError):perform_update(self.target,self.rev,123,stages.append,lambda _:None)
        self.assertEqual(stages,[0,1,2,3]);install.assert_not_called()

class FinalVersionTests(ManagerTests):
    # Reuse the fixtures without repeating the earlier suite.
    def example(self,name="Act 2",extra=False):
        data={"name":name,"version":1,"skills":[{"id":"SkillGemGrenade","level_interval":[1,30],"support_skills":[{"id":"SupportGemFire"}]}],
              "inventory_slots":[{"inventory_id":"Crossbow","level_interval":[1,90]}]}
        if extra:data["skills"].append({"id":"SkillGemOil","level_interval":20})
        return data

    def add_example(self,name="Act 2.build",extra=False):
        return self.m.import_files("Mercenario",[self.source(name,json.dumps(self.example(Path(name).stem,extra)).encode())])

    def test_v2_progression_and_compatibility(self):
        from manager import variant_key,inspect_data
        for name in ("Endgame.build","Level 90.build","Act 10.build","Act 2.build","Level 20.build"):
            self.add_example(name)
        self.assertEqual([x.name for x in self.m.sorted_builds("Mercenario")],["Act 2.build","Act 10.build","Level 20.build","Level 90.build","Endgame.build"])
        self.assertFalse(inspect_data(self.example()))
        self.assertTrue(inspect_data({"name":"Future","version":2,"skills":[{"id":"x","level_interval":[30,1]}]}))
        self.assertTrue(inspect_data({}))

    def test_v2_goals_and_comparison(self):
        from manager import objective_entries,compare_variants
        a=self.example();b=self.example(extra=True)
        self.assertEqual(len(objective_entries(b,20)),4)
        self.assertEqual(len(objective_entries(b,21)),3)
        self.assertEqual(len(objective_entries(b,40)),1)
        self.assertEqual(compare_variants(a,b)["skills"]["added"][0]["id"],"SkillGemOil")
        self.add_example(extra=True)
        goals,_=self.m.goals("Mercenario","Act 2.build",20)
        self.m.toggle_goal("Mercenario","Act 2.build",goals[0]["key"])
        self.m.set_assistant_level("Mercenario",20)
        restarted=Manager(self.root/"app")
        self.assertTrue(restarted.goals("Mercenario","Act 2.build",20)[0][0]["done"])
        self.assertEqual(restarted.assistant_state("Mercenario")["level"],20)
        restarted.move_build("Mercenario","Act 2.build","Bruja")
        self.assertTrue(restarted.goals("Bruja","Act 2.build",20)[0][0]["done"])

    def test_v2_archive_and_restore(self):
        self.add_example()
        self.m.activate("Mercenario",["Act 2.build"])
        self.m.archive_group("Mercenario")
        self.assertNotIn("Mercenario",self.m.filtered_groups())
        self.assertIn("Mercenario",self.m.filtered_groups(archived_only=True))
        self.assertEqual(self.m.active_count(),1)
        self.m.archive_group("Mercenario",False)
        self.assertIn("Mercenario",self.m.filtered_groups())

    def test_v2_profile_roundtrip(self):
        self.add_example(extra=True)
        self.m.save_profile("Mercenario","notes","https://mobalytics.gg/poe-2/builds/example",["granadas"])
        self.m.toggle_favorite("Mercenario")
        self.m.save_integration("Mercenario",pob="code",patch="1.0",remote="https://example.com/a.build",remote_hash="a"*64)
        self.m.set_assistant_level("Mercenario",20)
        goal=self.m.goals("Mercenario","Act 2.build")[0][0]
        self.m.toggle_goal("Mercenario","Act 2.build",goal["key"])
        dest=self.m.export_profile("Mercenario",self.root/"profile.zip")
        group=self.m.import_profile(dest)
        self.assertEqual(group,"Mercenario (2)")
        self.assertEqual(self.m.profile(group),self.m.profile("Mercenario"))
        self.assertEqual(self.m.integration(group),self.m.integration("Mercenario"))
        self.assertEqual(self.m.assistant_state(group),self.m.assistant_state("Mercenario"))
        self.assertIn(group,self.m.favorites())
        self.assertEqual(self.m.build(group,"Act 2.build").read_bytes(),self.m.build("Mercenario","Act 2.build").read_bytes())

    def test_v2_profile_rejects_traversal(self):
        dest=self.root/"bad.zip"
        with zipfile.ZipFile(dest,"w") as z:
            z.writestr("_poe2_profile.json",json.dumps({"format":"poe2-build-manager-profile","version":1,"name":"Bad"}))
            z.writestr("files/../evil.build",b"x")
        with self.assertRaises(ValueError):self.m.import_profile(dest)
        self.assertNotIn("Bad",self.m.groups())

    def test_v2_direct_guide_link(self):
        from manager import direct_download_name,guide_search_url,download_guide_file
        self.assertEqual(direct_download_name("https://example.com/test.build?download=1"),"test.build")
        self.assertFalse(direct_download_name("https://mobalytics.gg/poe-2/builds/test"))
        self.assertFalse(direct_download_name("http://example.com/test.build"))
        self.assertIn("mobalytics.gg",guide_search_url("mobalytics","granadas"))
        with self.assertRaises(ValueError):download_guide_file("https://localhost/a.build")

    def test_v2_installer_script(self):
        from manager import installer_script
        script=installer_script(["app.ico","PoE2BuildManager.exe"])
        self.assertIn("PrivilegesRequired=lowest",script)
        self.assertIn("AppVersion=2.2",script)
        self.assertIn("OutputBaseFilename=PoE2BuildManager-Setup-2.2",script)
        with self.assertRaises(ValueError):installer_script(["../bad"])

# Only add the seven new tests, not inherited tests.
for _name in dir(ManagerTests):
    if _name.startswith("test_"):setattr(FinalVersionTests,_name,None)

class SimplifiedLibraryTests(unittest.TestCase):
    def test_edit_guide_preserves_previous_metadata_and_rejects_bad_urls(self):
        with tempfile.TemporaryDirectory() as temp:
            m=Manager(Path(temp).resolve()/"data")
            group=m.add_group("Mercenario")
            m.save_profile(group,notes="old notes",guide="https://example.com/old",tags=["test"],progress=["act1"])
            before=m.profile(group)
            self.assertEqual(m.set_guide(group," https://mobalytics.gg/poe-2/builds/example "),"https://mobalytics.gg/poe-2/builds/example")
            m=Manager(m.base)
            after=m.profile(group)
            self.assertEqual(after,{**before,"guide":"https://mobalytics.gg/poe-2/builds/example"})
            for bad in ("file:///C:/test","javascript:alert(1)","https://user:pass@example.com"):
                with self.assertRaises(ValueError):m.set_guide(group,bad)
                self.assertEqual(m.profile(group),after)
            m.set_guide(group,"")
            self.assertEqual(m.profile(group),{**before,"guide":""})

    def test_managed_groups_follow_switch_and_keep_external(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp).resolve()
            m=Manager(root/"data");a=m.add_group("A");b=m.add_group("B")
            game=root/"BuildPlanner";game.mkdir();m.set_game(game)
            paths=[]
            for n in ("Act 1","Act 2","Endgame"):
                p=root/(n+".build");p.write_bytes(n.encode());paths.append(p)
            m.import_files(a,paths[:2]);m.import_files(b,paths[2:])
            foreign=game/"external.build";foreign.write_bytes(b"external")
            m.activate(a,[p.name for p in paths[:2]])
            self.assertEqual(m.managed_groups(),{a});self.assertEqual(m.active_count(),2)
            m.activate(b,[paths[2].name])
            self.assertEqual(m.managed_groups(),{b});self.assertEqual(m.active_count(),1)
            self.assertEqual(foreign.read_bytes(),b"external")
            self.assertEqual(len(m.builds(a)),2)
            m.deactivate();self.assertEqual(m.managed_groups(),set())
            self.assertEqual(list(game.iterdir()),[foreign])

class SimpleUITests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("GITHUB_ACTIONS")=="true" or os.environ.get("POE2_UI_TEST")=="1","UI smoke test reserved for CI or explicit opt-in")
    def test_library_selection_links_and_switch(self):
        import tkinter as tk
        import importlib.util
        from importlib.machinery import SourceFileLoader
        try:probe=tk.Tk()
        except tk.TclError:self.skipTest("Desktop display unavailable")
        else:probe.destroy()
        loader=SourceFileLoader("simple_test_ui",str(Path(__file__).with_name("app.pyw")))
        mod=importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name,loader));loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp).resolve()
            m=Manager(path/"data")
            game=path/"BuildPlanner";game.mkdir();m.set_game(game)
            with patch.object(mod,"Manager",return_value=m),patch.object(mod.App,"start_update_check"),patch.object(mod.App,"start_cleanup"):
                app=mod.App()
                try:
                    errors=[];app.report_callback_exception=lambda exc,value,tb:errors.append(str(value))
                    app.update();self.assertEqual(app.welcome.winfo_manager(),"pack")
                    group=m.add_group("Mercenario")
                    src=path/"Act 1.build";src.write_text(json.dumps({"name":"Act 1","version":1}),encoding="utf-8")
                    src2=path/"Act 2.build";src2.write_text(json.dumps({"name":"Act 2","version":1}),encoding="utf-8")
                    m.import_files(group,[src,src2]);m.set_guide(group,"https://example.com/mercenary")
                    other=m.add_group("Bruja")
                    src3=path/"Endgame.build";src3.write_text(json.dumps({"name":"Endgame","version":1}),encoding="utf-8")
                    m.import_files(other,[src3]);m.archive_group(other)
                    app.select_group(group);app.update()
                    self.assertEqual(app.work.winfo_manager(),"pack")
                    self.assertEqual(app.all_names,["Act 1.build","Act 2.build"])
                    self.assertTrue(app.tree.exists(other))
                    self.assertEqual(app.open_guide_btn.cget("state"),"normal")
                    with patch.object(mod.webbrowser,"open_new_tab",return_value=True) as browser:
                        app.open_guide_btn.invoke()
                        browser.assert_called_once_with("https://example.com/mercenary")
                    app.variant_tree.selection_set("Act 2.build");app.update()
                    self.assertEqual(app.selected(),["Act 2.build"])
                    app.activate_selection_btn.invoke();app.update()
                    self.assertEqual(m.active_count(),1)
                    self.assertEqual(m.managed_groups(),{group})
                    app.select_group(other);app.update()
                    self.assertEqual(app.open_guide_btn.cget("state"),"disabled")
                    app.activate_build_btn.invoke();app.update()
                    self.assertEqual(m.managed_groups(),{other})
                    self.assertEqual(m.active_count(),1)
                    app.change_language(1);app.update()
                    self.assertEqual(app.heading.cget("text"),other)
                    self.assertFalse(errors,errors)
                    self.assertFalse(hasattr(app,"banner"));self.assertFalse(hasattr(app,"show_assistant"))
                finally:app.destroy()

if __name__=="__main__":unittest.main()
