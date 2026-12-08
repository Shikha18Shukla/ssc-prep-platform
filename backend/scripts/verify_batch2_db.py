from sqlalchemy import create_engine,text
from sqlalchemy.orm import Session
DSN="postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep"
chs=["simple-interest","compound-interest","ratio-and-proportion","partnership","average"]
with Session(create_engine(DSN)) as db:
    for slug in chs:
        rows=db.execute(text("select q.difficulty::text d,count(*) c from questions q join chapters c on c.id=q.chapter_id where c.slug=:s and q.is_active and not q.is_pyq group by q.difficulty order by q.difficulty"),{"s":slug}).all()
        print(slug, [(r.d,r.c) for r in rows], "total", sum(r.c for r in rows))
    print("pyq target", db.execute(text("select count(*) from questions q join chapters c on c.id=q.chapter_id where c.slug in ('simple-interest','compound-interest','ratio-and-proportion','partnership','average') and q.is_pyq")).scalar())
    print("attempts/history/rotations", db.execute(text("select (select count(*) from test_attempts),(select count(*) from user_question_history),(select count(*) from user_chapter_rotations)")).one())
