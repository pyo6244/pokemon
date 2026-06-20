# Pokémon Champions Team Builder

## 프로젝트 소개

Pokémon Champions Team Builder는 Pokémon Champions 대전을 위한 팀을 구성하고 관리할 수 있는 프로그램입니다.

사용자는 포켓몬, 기술, 특성, 아이템, 성격 정보를 조회할 수 있으며 자신만의 팀을 저장하고 불러올 수 있습니다.

본 프로젝트는 Python, Flet, DuckDB를 사용하여 개발되었습니다.

---

## 개발 환경

* Python 3.12
* Flet
* DuckDB
* VS Code

---

## 주요 기능

### 포켓몬 도감

* 포켓몬 검색
* 포켓몬 상세 정보 조회
* 종족값 확인
* 이미지 출력

### 기술 조회

* 포켓몬이 배울 수 있는 기술 조회
* 기술 설명 확인

### 특성 조회

* 포켓몬별 특성 조회
* 특성 설명 확인

### 아이템 도감

* 아이템 검색
* 아이템 설명 확인

### 성격 도감

* 성격 정보 조회
* 상승 능력치 및 하락 능력치 확인

### 팀 빌더

* 6마리 파티 구성
* 포켓몬 선택
* 아이템 선택
* 성격 선택
* 기술 4개 선택

### 팀 저장 및 불러오기

* 팀 저장
* 팀 목록 조회
* 팀 불러오기
* 팀 삭제

### 추천 기술

* 포켓몬별 추천 기술 조회
* 사용률 그래프 출력

---

## 데이터베이스 구성

### Entity Table

* pokemon
* skill
* ability
* item
* nature
* team

### Relationship Table

* pokemon_skill
* pokemon_ability
* pokemon_recommended_skill
* team_pokemon
* team_skill

---

## 프로젝트 구조

```text
DB_PROJ
│
├── data
│   ├── pokemon.csv
│   ├── skill.csv
│   ├── ability.csv
│   ├── item.csv
│   ├── pokemon_skill.csv
│   ├── pokemon_ability.csv
│   ├── pokemon_recommended_skill.csv
│   └── pokemon_natures.csv
│
├── main.py
├── init.py
├── requirements.txt
└── README.md
```

---

## 실행 방법

### 라이브러리 설치

```bash
pip install -r requirements.txt
```

### 데이터베이스 생성

```bash
python init.py
```

### 프로그램 실행

```bash
python main.py
```

---

## 사용 기술

* Python
* Flet
* DuckDB
* SQL
* Git
* GitHub

---

## 제작자

* 호록
* 데이터베이스 프로젝트
