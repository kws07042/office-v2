# Live-only v006 poses have no static RIG_PARTS record. Register after heroine_sprites.
init -3 python:
    def _register_v006(bounds):
        for name, box in bounds.items():
            who, outfit, pose = name.split("_")
            if live_rig_ready(who, outfit, pose):
                expressions = live_rig_expressions(who, outfit, pose)
                SPRITE_SET.setdefault((who, outfit, pose), set()).update(expressions)
                for expression in expressions:
                    path = "images/characters/%s/%s_%s.png" % (who, name, expression)
                    SPRITE_METRICS[path] = box
    _register_v006({
        "jihyun_underwear_pose01": [
            44,
            1549
        ],
        "jihyun_underwear_pose02": [
            43,
            1532
        ],
        "ria_underwear_pose01": [
            54,
            1510
        ],
        "ria_underwear_pose02": [
            47,
            1535
        ],
        "seoyun_underwear_pose01": [
            43,
            1530
        ],
        "seoyun_underwear_pose02": [
            33,
            1541
        ],
        "yujin_underwear_pose01": [
            39,
            1542
        ],
        "yujin_underwear_pose02": [
            45,
            1512
        ]
    })
