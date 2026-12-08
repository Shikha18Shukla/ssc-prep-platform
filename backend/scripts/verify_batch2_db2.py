from sqlalchemy import create_engine,text
from sqlalchemy.orm import Session
DSN="postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep"
with Session(create_engine(DSN)) as db:
    print("chapter rows:")
    for r in db.execute(text("select c.id,c.slug,s.slug subj,e.slug exam,sc.slug cat from chapters c join subjects s on s.id=c.subject_id join exams e on e.id=s.exam_id left join subcategories sc on sc.id=c.subcategory_id where c.slug in ('simple-interest','compound-interest','ratio-and-proportion','partnership','average') order by c.slug,e.slug,s.slug")):
        print(r)
    print("SSC counts:")
    q=text("""
    select c.slug, q.difficulty::text d, count(*) n from questions q
    join chapters c on c.id=q.chapter_id
    join subjects s on s.id=c.subject_id
    join exams e on e.id=s.exam_id
    left join subcategories sc on sc.id=c.subcategory_id
    where e.slug='ssc' and s.slug='maths' and sc.slug='arithmetic-maths' and q.is_active and not q.is_pyq
    and c.slug in ('simple-interest','compound-interest','ratio-and-proportion','partnership','average','percentage','profit-and-loss','discount')
    group by c.slug,q.difficulty order by c.slug,q.difficulty""")
    for r in db.execute(q): print(r)
