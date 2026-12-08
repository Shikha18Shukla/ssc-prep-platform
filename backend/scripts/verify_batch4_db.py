from sqlalchemy import create_engine,text
from sqlalchemy.orm import Session
DSN="postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep"
slugs=["train","boat-and-stream","data-interpretation","race"]
with Session(create_engine(DSN)) as db:
    q=text("""
    select c.slug, q.difficulty::text d, q.is_pyq, count(*) n from questions q
    join chapters c on c.id=q.chapter_id
    join subjects s on s.id=c.subject_id
    join exams e on e.id=s.exam_id
    left join subcategories sc on sc.id=c.subcategory_id
    where e.slug='ssc' and s.slug='maths' and sc.slug='arithmetic-maths' and q.is_active
    and c.slug = any(:slugs)
    group by c.slug,q.difficulty,q.is_pyq order by c.slug,q.difficulty,q.is_pyq""")
    for r in db.execute(q,{"slugs":slugs}): print(r)
    print("--- samples (6 each, varied difficulty) ---")
    for slug in slugs:
        rows=db.execute(text("select q.difficulty::text, left(q.question_text,300) from questions q join chapters c on c.id=q.chapter_id where c.slug=:s and q.is_active order by q.difficulty, q.created_at limit 6"),{"s":slug}).all()
        for r in rows: print(slug, r[0], "|", r[1].replace(chr(10)," "))
