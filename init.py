import duckdb

con = duckdb.connect("pokemon.db")

csv_files = {
    "pokemon": "data/pokemon.csv",
    "skill": "data/skill.csv",
    "ability": "data/ability.csv",
    "item": "data/item.csv",
    "pokemon_skill": "data/pokemon_skill.csv",
    "pokemon_recommended_skill": "data/pokemon_recommended_skill.csv",
    "pokemon_ability": "data/pokemon_ability.csv",
    "nature": "data/pokemon_natures.csv",
}

for table, path in csv_files.items():
    con.execute(f"DROP TABLE IF EXISTS {table}")
    con.execute(f"""
        CREATE TABLE {table} AS
        SELECT *
        FROM read_csv_auto('{path}', header=True)
    """)
    print(f"{table} 테이블 생성 완료")


con.execute("""
CREATE TABLE IF NOT EXISTS team (
    team_id INTEGER,
    team_name VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

con.execute("""
CREATE TABLE IF NOT EXISTS team_pokemon (
    team_id INTEGER,
    pokemon_id INTEGER,
    pokemon_order INTEGER,
    item_id INTEGER,
    nature_name VARCHAR
)
""")

con.execute("""
CREATE TABLE IF NOT EXISTS team_skill (
    team_id INTEGER,
    pokemon_order INTEGER,
    skill_id INTEGER,
    skill_order INTEGER
)
""")

print("team 테이블 생성 완료")
print("team_pokemon 테이블 생성 완료")

con.close()
print("DB 생성 완료")