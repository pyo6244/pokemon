import flet as ft
import duckdb

DB = "pokemon.db"


def get_data(sql, data=None):
    con = duckdb.connect(DB, read_only=True)
    result = con.execute(sql, data or []).fetchall()
    con.close()
    return result


def clean_name(name):
    name = str(name).strip()
    if name.startswith("메가 "):
        name = name.replace("메가 ", "", 1)
    if name.startswith("메가"):
        name = name.replace("메가", "", 1)
    if "리자몽X" in name or "리자몽Y" in name:
        return "리자몽"
    if "라이츄X" in name or "라이츄Y" in name:
        return "라이츄"
    return name.strip()


def main(page: ft.Page):
    page.title = "Pokemon Champions Team Builder"
    page.window_width = 1450
    page.window_height = 850
    page.padding = 15

    now_slot = 0

    party = []
    for i in range(6):
        party.append({
            "pokemon_id": None,
            "name": "",
            "item_id": None,
            "nature": "",
            "skills": [None, None, None, None],
            "item_word": "",
            "nature_word": "",
            "skill_word": "",
        })

    item_boxes = {}
    nature_boxes = {}
    skill_boxes = {}
    item_search_boxes = {}
    nature_search_boxes = {}
    skill_search_boxes = {}

    left_box = ft.Column(scroll=ft.ScrollMode.AUTO)
    center_box = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
    editor_box = ft.Column(scroll=ft.ScrollMode.AUTO)
    saved_team_box = ft.Column(scroll=ft.ScrollMode.AUTO, height=230)

    team_name_txt = ft.TextField(label="팀 이름", width=230)
    pokemon_search_txt = ft.TextField(label="포켓몬 검색", width=260)
    item_search_txt = ft.TextField(label="아이템 검색", width=260)

    def msg(text):
        page.snack_bar = ft.SnackBar(ft.Text(text))
        page.snack_bar.open = True
        page.update()

    def get_item_name(item_id):
        if not item_id:
            return "없음"
        rows = get_data("SELECT item_name FROM item WHERE item_id = ?", [item_id])
        return rows[0][0] if rows else "없음"

    def get_skill_name(skill_id):
        if not skill_id:
            return "없음"
        rows = get_data("SELECT skill_name FROM skill WHERE skill_id = ?", [skill_id])
        return rows[0][0] if rows else "없음"

    def get_items(word=""):
        if word:
            return get_data("""
                SELECT item_id, item_name
                FROM item
                WHERE item_name LIKE ?
                ORDER BY item_id
            """, [f"%{word}%"])
        return get_data("SELECT item_id, item_name FROM item ORDER BY item_id")

    def get_natures(word=""):
        if word:
            return get_data("""
                SELECT 성격
                FROM nature
                WHERE 성격 LIKE ?
                ORDER BY 성격
            """, [f"%{word}%"])
        return get_data("SELECT 성격 FROM nature ORDER BY 성격")

    def get_pokemon_skills(pokemon_name, word=""):
        base = clean_name(pokemon_name)
        if word:
            return get_data("""
                SELECT s.skill_id, s.skill_name
                FROM pokemon_skill ps
                JOIN skill s ON ps.skill_id = s.skill_id
                WHERE ps.pokemon_name = ?
                  AND s.skill_name LIKE ?
                ORDER BY s.skill_name
            """, [base, f"%{word}%"])
        return get_data("""
            SELECT s.skill_id, s.skill_name
            FROM pokemon_skill ps
            JOIN skill s ON ps.skill_id = s.skill_id
            WHERE ps.pokemon_name = ?
            ORDER BY s.skill_name
        """, [base])

    def read_inputs():
        for idx in range(6):
            if idx in item_search_boxes:
                party[idx]["item_word"] = item_search_boxes[idx].value.strip()

            if idx in nature_search_boxes:
                party[idx]["nature_word"] = nature_search_boxes[idx].value.strip()

            if idx in skill_search_boxes:
                party[idx]["skill_word"] = skill_search_boxes[idx].value.strip()

            if idx in item_boxes:
                v = item_boxes[idx].value
                party[idx]["item_id"] = int(v) if v else None

            if idx in nature_boxes:
                v = nature_boxes[idx].value
                party[idx]["nature"] = v if v else ""

            for s_idx in range(4):
                key = (idx, s_idx)
                if key in skill_boxes:
                    v = skill_boxes[key].value
                    party[idx]["skills"][s_idx] = int(v) if v else None

    def choose_slot(idx):
        nonlocal now_slot
        read_inputs()
        now_slot = idx
        reload_party()
        reload_editor()

    def clear_slot(idx):
        read_inputs()
        party[idx] = {
            "pokemon_id": None,
            "name": "",
            "item_id": None,
            "nature": "",
            "skills": [None, None, None, None],
            "item_word": "",
            "nature_word": "",
            "skill_word": "",
        }
        reload_party()
        reload_editor()

    def put_pokemon(pid, name):
        read_inputs()
        party[now_slot]["pokemon_id"] = pid
        party[now_slot]["name"] = name
        party[now_slot]["item_id"] = None
        party[now_slot]["nature"] = ""
        party[now_slot]["skills"] = [None, None, None, None]
        party[now_slot]["item_word"] = ""
        party[now_slot]["nature_word"] = ""
        party[now_slot]["skill_word"] = ""
        reload_party()
        reload_editor()
        msg(f"{name}을(를) #{now_slot + 1}에 넣었습니다.")

    def make_item_options(p):
        rows = get_items(p.get("item_word", ""))
        options = [ft.dropdown.Option("", "없음")]
        used = set()

        for iid, name in rows:
            options.append(ft.dropdown.Option(str(iid), name))
            used.add(int(iid))

        if p["item_id"] and int(p["item_id"]) not in used:
            options.append(ft.dropdown.Option(str(p["item_id"]), get_item_name(p["item_id"])))

        return options

    def make_nature_options(p):
        rows = get_natures(p.get("nature_word", ""))
        options = [ft.dropdown.Option("", "없음")]
        used = set()

        for row in rows:
            name = row[0]
            options.append(ft.dropdown.Option(name, name))
            used.add(name)

        if p["nature"] and p["nature"] not in used:
            options.append(ft.dropdown.Option(p["nature"], p["nature"]))

        return options

    def make_skill_options(p):
        rows = get_pokemon_skills(p["name"], p.get("skill_word", ""))
        options = [ft.dropdown.Option("", "없음")]
        used = set()

        for sid, name in rows:
            options.append(ft.dropdown.Option(str(sid), name))
            used.add(int(sid))

        for sid in p["skills"]:
            if sid and int(sid) not in used:
                options.append(ft.dropdown.Option(str(sid), get_skill_name(sid)))
                used.add(int(sid))

        return options

    def reload_party():
        left_box.controls.clear()
        left_box.controls.append(ft.Text("파티 리스트", size=24, weight=ft.FontWeight.BOLD))

        for i, p in enumerate(party):
            selected = i == now_slot
            card_bg = ft.Colors.BLUE_50 if selected else ft.Colors.WHITE

            content = ft.Column([
                ft.Row(
                    [
                        ft.Text(f"#{i + 1}", size=16, weight=ft.FontWeight.BOLD),
                        ft.TextButton("선택", on_click=lambda e, idx=i: choose_slot(idx)),
                        ft.TextButton("삭제", on_click=lambda e, idx=i: clear_slot(idx)),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                )
            ])

            if p["pokemon_id"]:
                row = get_data("""
                    SELECT type1, type2, image_url
                    FROM pokemon
                    WHERE pokemon_id = ?
                """, [p["pokemon_id"]])

                if row:
                    t1, t2, img = row[0]
                    type_text = t1 if not t2 else f"{t1} / {t2}"
                else:
                    img = ""
                    type_text = ""

                skill_names = []
                for sid in p["skills"]:
                    if sid:
                        skill_names.append(get_skill_name(sid))

                content.controls.append(
                    ft.Row(
                        [
                            ft.Image(src=img, width=65, height=65),
                            ft.Column(
                                [
                                    ft.Text(p["name"], size=18, weight=ft.FontWeight.BOLD),
                                    ft.Text(type_text),
                                    ft.Text(f"아이템: {get_item_name(p['item_id'])}"),
                                    ft.Text(f"성격: {p['nature'] if p['nature'] else '없음'}"),
                                    ft.Text(f"기술: {', '.join(skill_names) if skill_names else '없음'}"),
                                ],
                                expand=True,
                            ),
                        ]
                    )
                )
            else:
                content.controls.append(
                    ft.Container(
                        height=90,
                        content=ft.Row(
                            [ft.Text("+", size=40)],
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                    )
                )

            left_box.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=10,
                        bgcolor=card_bg,
                        content=content,
                    )
                )
            )

        page.update()

    def reload_editor():
        item_boxes.clear()
        nature_boxes.clear()
        skill_boxes.clear()
        item_search_boxes.clear()
        nature_search_boxes.clear()
        skill_search_boxes.clear()

        editor_box.controls.clear()
        editor_box.controls.append(ft.Text(f"#{now_slot + 1} 편집", size=24, weight=ft.FontWeight.BOLD))

        p = party[now_slot]

        if not p["pokemon_id"]:
            editor_box.controls.append(ft.Text("가운데 포켓몬 도감에서 포켓몬을 선택하세요."))
            page.update()
            return

        row = get_data("""
            SELECT pokemon_name, type1, type2, hp, attack, defense,
                   sp_attack, sp_defense, speed, total, image_url
            FROM pokemon
            WHERE pokemon_id = ?
        """, [p["pokemon_id"]])

        if not row:
            return

        name, t1, t2, hp, atk, df, spa, spd, spe, total, img = row[0]
        type_text = t1 if not t2 else f"{t1} / {t2}"

        editor_box.controls.append(
            ft.Row(
                [
                    ft.Image(src=img, width=110, height=110),
                    ft.Column(
                        [
                            ft.Text(name, size=24, weight=ft.FontWeight.BOLD),
                            ft.Text(f"타입: {type_text}"),
                            ft.Text(f"합계: {total}"),
                        ]
                    ),
                ]
            )
        )

        editor_box.controls.append(ft.Divider())

        stats = [
            ("HP", hp),
            ("공격", atk),
            ("방어", df),
            ("특공", spa),
            ("특방", spd),
            ("스피드", spe),
        ]

        for stat_name, value in stats:
            editor_box.controls.append(
                ft.Row(
                    [
                        ft.Text(stat_name, width=60),
                        ft.ProgressBar(value=float(value) / 200, width=160),
                        ft.Text(str(value)),
                    ]
                )
            )

        editor_box.controls.append(ft.Divider())

        item_find = ft.TextField(label="아이템 검색", width=230, value=p.get("item_word", ""))
        item_search_boxes[now_slot] = item_find

        item_dd = ft.Dropdown(
            label="아이템 선택",
            width=240,
            value=str(p["item_id"]) if p["item_id"] else "",
            options=make_item_options(p),
        )
        item_boxes[now_slot] = item_dd

        nature_find = ft.TextField(label="성격 검색", width=230, value=p.get("nature_word", ""))
        nature_search_boxes[now_slot] = nature_find

        nature_dd = ft.Dropdown(
            label="성격 선택",
            width=240,
            value=p["nature"] if p["nature"] else "",
            options=make_nature_options(p),
        )
        nature_boxes[now_slot] = nature_dd

        editor_box.controls.append(ft.Text("아이템 / 성격", size=20, weight=ft.FontWeight.BOLD))
        editor_box.controls.append(
            ft.Row(
                [
                    item_find,
                    ft.ElevatedButton("검색", on_click=lambda e: search_editor_item()),
                    ft.TextButton("전체", on_click=lambda e: clear_editor_item()),
                ]
            )
        )
        editor_box.controls.append(item_dd)

        editor_box.controls.append(
            ft.Row(
                [
                    nature_find,
                    ft.ElevatedButton("검색", on_click=lambda e: search_editor_nature()),
                    ft.TextButton("전체", on_click=lambda e: clear_editor_nature()),
                ]
            )
        )
        editor_box.controls.append(nature_dd)

        editor_box.controls.append(ft.Divider())

        best_skills = get_data("""
            SELECT s.skill_name, s.skill_type, r.usage_rate
            FROM pokemon_recommended_skill r
            JOIN skill s ON r.skill_id = s.skill_id
            WHERE r.pokemon_name = ?
            ORDER BY r.usage_rate DESC
        """, [clean_name(name)])

        editor_box.controls.append(ft.Text("주력 기술", size=20, weight=ft.FontWeight.BOLD))

        if best_skills:
            for sname, stype, rate in best_skills:
                rate = float(rate) if rate else 0
                editor_box.controls.append(
                    ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text(f"{sname} ({stype})", width=170),
                                    ft.Text(f"{rate}%"),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            ft.ProgressBar(value=rate / 100, width=240),
                        ]
                    )
                )
        else:
            editor_box.controls.append(ft.Text("주력 기술 데이터 없음"))

        editor_box.controls.append(ft.Divider())
        editor_box.controls.append(ft.Text("기술 선택", size=20, weight=ft.FontWeight.BOLD))

        skill_find = ft.TextField(label="기술 검색", width=230, value=p.get("skill_word", ""))
        skill_search_boxes[now_slot] = skill_find

        editor_box.controls.append(
            ft.Row(
                [
                    skill_find,
                    ft.ElevatedButton("검색", on_click=lambda e: search_editor_skill()),
                    ft.TextButton("전체", on_click=lambda e: clear_editor_skill()),
                ]
            )
        )

        skill_options = make_skill_options(p)

        for s_idx in range(4):
            skill_dd = ft.Dropdown(
                label=f"기술 {s_idx + 1}",
                width=240,
                value=str(p["skills"][s_idx]) if p["skills"][s_idx] else "",
                options=skill_options,
            )
            skill_boxes[(now_slot, s_idx)] = skill_dd
            editor_box.controls.append(skill_dd)

        page.update()

    def search_editor_item():
        read_inputs()
        reload_editor()

    def clear_editor_item():
        read_inputs()
        party[now_slot]["item_word"] = ""
        reload_editor()

    def search_editor_nature():
        read_inputs()
        reload_editor()

    def clear_editor_nature():
        read_inputs()
        party[now_slot]["nature_word"] = ""
        reload_editor()

    def search_editor_skill():
        read_inputs()
        reload_editor()

    def clear_editor_skill():
        read_inputs()
        party[now_slot]["skill_word"] = ""
        reload_editor()

    def show_pokedex(e=None):
        center_box.controls.clear()
        center_box.controls.append(ft.Text("포켓몬 도감", size=28, weight=ft.FontWeight.BOLD))

        center_box.controls.append(
            ft.Row(
                [
                    pokemon_search_txt,
                    ft.ElevatedButton("검색", on_click=show_pokedex),
                    ft.ElevatedButton("전체", on_click=lambda e: clear_pokemon_search()),
                ]
            )
        )

        word = pokemon_search_txt.value.strip()

        if word:
            rows = get_data("""
                SELECT pokemon_id, pokemon_name, type1, type2, image_url
                FROM pokemon
                WHERE pokemon_name LIKE ?
                ORDER BY pokemon_id
                LIMIT 300
            """, [f"%{word}%"])
        else:
            rows = get_data("""
                SELECT pokemon_id, pokemon_name, type1, type2, image_url
                FROM pokemon
                ORDER BY pokemon_id
                LIMIT 300
            """)

        center_box.controls.append(ft.Text(f"총 {len(rows)}마리 표시"))

        for pid, pname, t1, t2, img in rows:
            type_text = t1 if not t2 else f"{t1} / {t2}"

            center_box.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=10,
                        content=ft.Row(
                            [
                                ft.Image(src=img, width=70, height=70),
                                ft.Column(
                                    [
                                        ft.Text(pname, size=18, weight=ft.FontWeight.BOLD),
                                        ft.Text(type_text),
                                    ],
                                    expand=True,
                                ),
                                ft.ElevatedButton(
                                    f"#{now_slot + 1}에 넣기",
                                    on_click=lambda e, id=pid, name=pname: put_pokemon(id, name),
                                ),
                                ft.TextButton(
                                    "상세",
                                    on_click=lambda e, id=pid: show_pokemon_detail(id),
                                ),
                            ]
                        ),
                    )
                )
            )

        page.update()

    def clear_pokemon_search():
        pokemon_search_txt.value = ""
        show_pokedex()

    def show_pokemon_detail(pid):
        center_box.controls.clear()

        row = get_data("""
            SELECT pokemon_id, pokemon_name, type1, type2, hp, attack, defense,
                   sp_attack, sp_defense, speed, total, image_url
            FROM pokemon
            WHERE pokemon_id = ?
        """, [pid])

        if not row:
            return

        pid, pname, t1, t2, hp, atk, df, spa, spd, spe, total, img = row[0]
        type_text = t1 if not t2 else f"{t1} / {t2}"

        center_box.controls.append(ft.Text(pname, size=30, weight=ft.FontWeight.BOLD))
        center_box.controls.append(
            ft.Row(
                [
                    ft.Image(src=img, width=150, height=150),
                    ft.Column(
                        [
                            ft.Text(f"타입: {type_text}"),
                            ft.Text(f"HP: {hp}"),
                            ft.Text(f"공격: {atk}"),
                            ft.Text(f"방어: {df}"),
                            ft.Text(f"특공: {spa}"),
                            ft.Text(f"특방: {spd}"),
                            ft.Text(f"스피드: {spe}"),
                            ft.Text(f"합계: {total}"),
                        ]
                    ),
                ]
            )
        )

        center_box.controls.append(ft.Divider())
        center_box.controls.append(ft.Text("주력 기술", size=22, weight=ft.FontWeight.BOLD))

        best_skills = get_data("""
            SELECT s.skill_name, s.skill_type, r.usage_rate
            FROM pokemon_recommended_skill r
            JOIN skill s ON r.skill_id = s.skill_id
            WHERE r.pokemon_name = ?
            ORDER BY r.usage_rate DESC
        """, [clean_name(pname)])

        if best_skills:
            for sname, stype, rate in best_skills:
                rate = float(rate) if rate else 0
                center_box.controls.append(
                    ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text(f"{sname} ({stype})", width=220),
                                    ft.Text(f"{rate}%"),
                                ]
                            ),
                            ft.ProgressBar(value=rate / 100, width=300),
                        ]
                    )
                )
        else:
            center_box.controls.append(ft.Text("주력 기술 데이터 없음"))

        center_box.controls.append(ft.Divider())
        center_box.controls.append(ft.Text("특성", size=22, weight=ft.FontWeight.BOLD))

        abilities = get_data("""
            SELECT a.ability_name, a.description
            FROM pokemon_ability pa
            JOIN ability a ON pa.ability_id = a.ability_id
            WHERE pa.pokemon_id = ?
        """, [pid])

        for a_name, desc in abilities:
            center_box.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=10,
                        content=ft.Column(
                            [
                                ft.Text(a_name, weight=ft.FontWeight.BOLD),
                                ft.Text(desc if desc else "설명 없음"),
                            ]
                        ),
                    )
                )
            )

        center_box.controls.append(ft.Divider())
        center_box.controls.append(ft.Text("배울 수 있는 기술", size=22, weight=ft.FontWeight.BOLD))

        skills = get_data("""
            SELECT s.skill_name, s.skill_type, s.category, s.power, s.accuracy, s.pp, s.description
            FROM pokemon_skill ps
            JOIN skill s ON ps.skill_id = s.skill_id
            WHERE ps.pokemon_name = ?
            ORDER BY s.skill_name
        """, [clean_name(pname)])

        skill_detail = ft.Container(
            padding=10,
            bgcolor=ft.Colors.GREY_100,
            content=ft.Text("기술명을 누르면 설명이 표시됩니다."),
        )

        center_box.controls.append(skill_detail)

        def show_skill(name, stype, cate, power, acc, pp, desc):
            skill_detail.content = ft.Column(
                [
                    ft.Text(name, size=20, weight=ft.FontWeight.BOLD),
                    ft.Text(f"타입: {stype}"),
                    ft.Text(f"분류: {cate}"),
                    ft.Text(f"위력: {power}"),
                    ft.Text(f"명중: {acc}"),
                    ft.Text(f"PP: {pp}"),
                    ft.Divider(),
                    ft.Text(desc if desc else "설명 없음"),
                ]
            )
            page.update()

        table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("기술명")),
                ft.DataColumn(ft.Text("타입")),
                ft.DataColumn(ft.Text("분류")),
                ft.DataColumn(ft.Text("위력")),
                ft.DataColumn(ft.Text("명중")),
                ft.DataColumn(ft.Text("PP")),
            ],
            rows=[],
        )

        for sname, stype, cate, power, acc, pp, desc in skills:
            table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.TextButton(
                                str(sname),
                                on_click=lambda e,
                                n=sname,
                                t=stype,
                                c=cate,
                                p=power,
                                a=acc,
                                ppv=pp,
                                d=desc: show_skill(n, t, c, p, a, ppv, d),
                            )
                        ),
                        ft.DataCell(ft.Text(str(stype))),
                        ft.DataCell(ft.Text(str(cate))),
                        ft.DataCell(ft.Text(str(power))),
                        ft.DataCell(ft.Text(str(acc))),
                        ft.DataCell(ft.Text(str(pp))),
                    ]
                )
            )

        center_box.controls.append(table)
        page.update()

    def show_items(e=None):
        center_box.controls.clear()
        center_box.controls.append(ft.Text("아이템 도감", size=28, weight=ft.FontWeight.BOLD))

        center_box.controls.append(
            ft.Row(
                [
                    item_search_txt,
                    ft.ElevatedButton("검색", on_click=show_items),
                    ft.ElevatedButton("전체", on_click=lambda e: clear_item_search()),
                ]
            )
        )

        word = item_search_txt.value.strip()

        if word:
            rows = get_data("""
                SELECT item_id, item_name, description
                FROM item
                WHERE item_name LIKE ?
                ORDER BY item_id
            """, [f"%{word}%"])
        else:
            rows = get_data("""
                SELECT item_id, item_name, description
                FROM item
                ORDER BY item_id
            """)

        center_box.controls.append(ft.Text(f"총 {len(rows)}개"))

        for item_id, item_name, desc in rows:
            center_box.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=10,
                        content=ft.Column(
                            [
                                ft.Text(str(item_name), size=18, weight=ft.FontWeight.BOLD),
                                ft.Text(str(desc) if desc else "설명 없음"),
                            ]
                        ),
                    )
                )
            )

        page.update()

    def clear_item_search():
        item_search_txt.value = ""
        show_items()

    def show_natures(e=None):
        center_box.controls.clear()

        rows = get_data("SELECT * FROM nature")

        center_box.controls.append(ft.Text("성격 도감", size=28, weight=ft.FontWeight.BOLD))
        center_box.controls.append(ft.Text(f"총 {len(rows)}개"))

        table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("성격")),
                ft.DataColumn(ft.Text("상승")),
                ft.DataColumn(ft.Text("하락")),
                ft.DataColumn(ft.Text("좋아하는 맛")),
                ft.DataColumn(ft.Text("싫어하는 맛")),
            ],
            rows=[],
        )

        for row in rows:
            name = row[0]
            up = row[3] if len(row) > 3 else ""
            down = row[4] if len(row) > 4 else ""
            like = row[5] if len(row) > 5 else ""
            hate = row[6] if len(row) > 6 else ""

            table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(name))),
                        ft.DataCell(ft.Text(str(up))),
                        ft.DataCell(ft.Text(str(down))),
                        ft.DataCell(ft.Text(str(like))),
                        ft.DataCell(ft.Text(str(hate))),
                    ]
                )
            )

        center_box.controls.append(table)
        page.update()

    def show_join(e=None):
        center_box.controls.clear()

        rows = get_data("""
            SELECT
                p.pokemon_name,
                s.skill_name,
                s.skill_type,
                r.usage_rate
            FROM pokemon p
            JOIN pokemon_recommended_skill r ON p.pokemon_id = r.pokemon_id
            JOIN skill s ON r.skill_id = s.skill_id
            ORDER BY r.usage_rate DESC
            LIMIT 30
        """)

        center_box.controls.append(ft.Text("3테이블 JOIN 예시", size=28, weight=ft.FontWeight.BOLD))
        center_box.controls.append(ft.Text("pokemon + pokemon_recommended_skill + skill"))

        table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("포켓몬")),
                ft.DataColumn(ft.Text("기술")),
                ft.DataColumn(ft.Text("타입")),
                ft.DataColumn(ft.Text("사용률")),
            ],
            rows=[],
        )

        for pname, sname, stype, rate in rows:
            table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(pname))),
                        ft.DataCell(ft.Text(str(sname))),
                        ft.DataCell(ft.Text(str(stype))),
                        ft.DataCell(ft.Text(str(rate))),
                    ]
                )
            )

        center_box.controls.append(table)
        page.update()

    def save_team(e):
        read_inputs()
        selected = [p for p in party if p["pokemon_id"]]

        if not selected:
            msg("저장할 포켓몬이 없습니다.")
            return

        con = duckdb.connect(DB)

        team_id = con.execute("""
            SELECT COALESCE(MAX(team_id), 0) + 1
            FROM team
        """).fetchone()[0]

        team_name = team_name_txt.value.strip()
        if team_name == "":
            team_name = f"내팀{team_id}"

        con.execute("""
            INSERT INTO team
            VALUES (?, ?, CURRENT_TIMESTAMP)
        """, [team_id, team_name])

        order = 1

        for p in party:
            if not p["pokemon_id"]:
                continue

            con.execute("""
                INSERT INTO team_pokemon
                VALUES (?, ?, ?, ?, ?)
            """, [
                team_id,
                p["pokemon_id"],
                order,
                p["item_id"],
                p["nature"],
            ])

            for s_idx, skill_id in enumerate(p["skills"], start=1):
                if skill_id:
                    con.execute("""
                        INSERT INTO team_skill
                        VALUES (?, ?, ?, ?)
                    """, [team_id, order, skill_id, s_idx])

            order += 1

        con.close()
        msg(f"{team_name} 저장 완료")
        reload_saved_teams()

    def load_team(team_id):
        nonlocal now_slot

        read_inputs()

        for i in range(6):
            party[i] = {
                "pokemon_id": None,
                "name": "",
                "item_id": None,
                "nature": "",
                "skills": [None, None, None, None],
                "item_word": "",
                "nature_word": "",
                "skill_word": "",
            }

        rows = get_data("""
            SELECT
                tp.pokemon_order,
                p.pokemon_id,
                p.pokemon_name,
                tp.item_id,
                tp.nature_name
            FROM team_pokemon tp
            JOIN pokemon p ON tp.pokemon_id = p.pokemon_id
            WHERE tp.team_id = ?
            ORDER BY tp.pokemon_order
        """, [team_id])

        for order, pid, pname, item_id, nature_name in rows:
            idx = order - 1

            skill_rows = get_data("""
                SELECT skill_id, skill_order
                FROM team_skill
                WHERE team_id = ?
                  AND pokemon_order = ?
                ORDER BY skill_order
            """, [team_id, order])

            skills = [None, None, None, None]

            for skill_id, skill_order in skill_rows:
                if 1 <= skill_order <= 4:
                    skills[skill_order - 1] = skill_id

            party[idx] = {
                "pokemon_id": pid,
                "name": pname,
                "item_id": item_id,
                "nature": nature_name if nature_name else "",
                "skills": skills,
                "item_word": "",
                "nature_word": "",
                "skill_word": "",
            }

        now_slot = 0
        reload_party()
        reload_editor()
        msg("팀을 불러왔습니다.")

    def delete_team(team_id):
        con = duckdb.connect(DB)

        con.execute("DELETE FROM team_skill WHERE team_id = ?", [team_id])
        con.execute("DELETE FROM team_pokemon WHERE team_id = ?", [team_id])
        con.execute("DELETE FROM team WHERE team_id = ?", [team_id])

        con.close()
        msg("팀을 삭제했습니다.")
        reload_saved_teams()

    def show_team_detail(team_id):
        center_box.controls.clear()

        team = get_data("""
            SELECT team_name, created_at
            FROM team
            WHERE team_id = ?
        """, [team_id])

        if team:
            team_name, created_at = team[0]
            center_box.controls.append(ft.Text(str(team_name), size=30, weight=ft.FontWeight.BOLD))
            center_box.controls.append(ft.Text(f"저장 시간: {created_at}"))
            center_box.controls.append(ft.Divider())

        rows = get_data("""
            SELECT
                tp.pokemon_order,
                p.pokemon_name,
                p.type1,
                p.type2,
                p.image_url,
                i.item_name,
                tp.nature_name
            FROM team_pokemon tp
            JOIN pokemon p ON tp.pokemon_id = p.pokemon_id
            LEFT JOIN item i ON tp.item_id = i.item_id
            WHERE tp.team_id = ?
            ORDER BY tp.pokemon_order
        """, [team_id])

        for order, pname, t1, t2, img, item_name, nature_name in rows:
            type_text = t1 if not t2 else f"{t1} / {t2}"

            skill_rows = get_data("""
                SELECT s.skill_name
                FROM team_skill ts
                JOIN skill s ON ts.skill_id = s.skill_id
                WHERE ts.team_id = ?
                  AND ts.pokemon_order = ?
                ORDER BY ts.skill_order
            """, [team_id, order])

            skill_text = ", ".join([s[0] for s in skill_rows]) if skill_rows else "없음"

            center_box.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=10,
                        content=ft.Row(
                            [
                                ft.Image(src=img, width=70, height=70),
                                ft.Column(
                                    [
                                        ft.Text(f"{order}. {pname}", size=18, weight=ft.FontWeight.BOLD),
                                        ft.Text(f"타입: {type_text}"),
                                        ft.Text(f"아이템: {item_name if item_name else '없음'}"),
                                        ft.Text(f"성격: {nature_name if nature_name else '없음'}"),
                                        ft.Text(f"기술: {skill_text}"),
                                    ],
                                    expand=True,
                                ),
                            ]
                        ),
                    )
                )
            )

        page.update()

    def reload_saved_teams():
        saved_team_box.controls.clear()
        saved_team_box.controls.append(ft.Text("저장된 팀", size=20, weight=ft.FontWeight.BOLD))

        teams = get_data("""
            SELECT team_id, team_name, created_at
            FROM team
            ORDER BY team_id DESC
        """)

        if not teams:
            saved_team_box.controls.append(ft.Text("저장된 팀 없음"))
        else:
            for team_id, team_name, created_at in teams:
                pokemons = get_data("""
                    SELECT p.pokemon_name
                    FROM team_pokemon tp
                    JOIN pokemon p ON tp.pokemon_id = p.pokemon_id
                    WHERE tp.team_id = ?
                    ORDER BY tp.pokemon_order
                """, [team_id])

                names = ", ".join([p[0] for p in pokemons])

                saved_team_box.controls.append(
                    ft.Card(
                        content=ft.Container(
                            padding=10,
                            content=ft.Column(
                                [
                                    ft.Text(str(team_name), weight=ft.FontWeight.BOLD),
                                    ft.Text(names if names else "포켓몬 없음"),
                                    ft.Row(
                                        [
                                            ft.ElevatedButton("불러오기", on_click=lambda e, tid=team_id: load_team(tid)),
                                            ft.ElevatedButton("상세", on_click=lambda e, tid=team_id: show_team_detail(tid)),
                                            ft.TextButton("삭제", on_click=lambda e, tid=team_id: delete_team(tid)),
                                        ]
                                    ),
                                ]
                            ),
                        )
                    )
                )

        page.update()

    left = ft.Container(
        width=310,
        content=left_box,
    )

    center = ft.Container(
        expand=True,
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.ElevatedButton("포켓몬 도감", on_click=show_pokedex),
                        ft.ElevatedButton("아이템 도감", on_click=show_items),
                        ft.ElevatedButton("성격 도감", on_click=show_natures),
                        ft.ElevatedButton("JOIN 예시", on_click=show_join),
                    ]
                ),
                ft.Divider(),
                center_box,
            ],
            expand=True,
        ),
    )

    right = ft.Container(
        width=350,
        padding=10,
        bgcolor=ft.Colors.BLUE_50,
        content=ft.Column(
            [
                editor_box,
                ft.Divider(),
                team_name_txt,
                ft.ElevatedButton("팀 저장", on_click=save_team),
                ft.Divider(),
                saved_team_box,
            ],
            scroll=ft.ScrollMode.AUTO,
        ),
    )

    page.add(
        ft.Row(
            [
                left,
                ft.VerticalDivider(),
                center,
                ft.VerticalDivider(),
                right,
            ],
            expand=True,
        )
    )

    reload_party()
    reload_editor()
    reload_saved_teams()
    show_pokedex()


ft.app(target=main)