testsuite motion_ui:
    testcase preferences_motion:
        run ShowMenu("preferences")
        pause .65
        screenshot "motion-menu.png"
        click id "motion_settings"
        pause .8
        assert eval renpy.get_screen("rig_preferences") is not None
        screenshot "motion-seoyun.png"
        click id "preview_jihyun"
        pause .45
        click id "preview_ria"
        pause .45
        click id "preview_yujin"
        pause .45
        screenshot "motion-yujin.png"
        drag pos (1625, 547) to pos (1728, 547) steps 9
        pause .25
        assert eval persistent.rig_bust > 120 and persistent.rig_hair == 100
        click id "motion_off"
        pause .2
        assert eval all(_motion_level(k)==0 for k in ("motion","breath","hair","bust"))
        click id "motion_reset"
        pause .2
        assert eval all(_motion_level(k)==1 for k in ("motion","breath","hair","bust"))
        click id "motion_back"
        pause .3
        assert eval renpy.get_screen("preferences") is not None
    teardown:
        exit

