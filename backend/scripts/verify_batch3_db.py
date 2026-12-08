from sqlalchemy import create_engine,text
from sqlalchemy.orm import Session
DSN="postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep"
slugs=["age","mixture","alligation","time-and-work","pipe-and-cistern","speed-time-and-distance","train","boat-and-stream","race"]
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
    print("--- sample texts age/mixture/alligation/timework/pipe/speed (first 3 each) ---")
    for slug in slugs[:6]:
        rows=db.execute(text("select left(q.question_text,160) from questions q join chapters c on c.id=q.chapter_id where c.slug=:s and q.is_active order by q.created_at limit 3"),{"s":slug}).all()
        for r in rows: print(slug,"|",r[0].replace(chr(10)," "))
