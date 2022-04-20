from subjects.models import Subject, Marking
from tags.models import Tag
import ast

def convert(line):
    subject_id = line['subject_id']
    cat = line['subject_type_id']
    name = line['name']
    name_cn = line['name_cn']
    release_date = None if not line['date'] else line['date']
    tag = line['tag']
    rating = line['rating']
    votes = line['votes']
    ranking = None if not line['ranking'] else line['ranking']
    tags = ast.literal_eval(tag)
    ratings = ast.literal_eval(rating)
    img_url = line['img_url']

    total = 0
    for k, v in ratings.items():
        total += k * v
    avg_rating = None if votes == 0 else total / votes

    subject = Subject.objects.create(
        id=subject_id,
        cat=cat,
        name=name,
        name_cn=name_cn,
        release_date=release_date,
        rating=avg_rating,
        ranking=ranking,
        votes=votes,
        img_url=img_url,
    )
    subject.save()
    print(subject)
    markings = []

    for name, marked_cnt in tags.items():
        tag, created = Tag.objects.get_or_create(name=name, cat=cat)
        if not created:
            tag.count += 1
            tag.save()
        markings.append(Marking(subject=subject, tag=tag, count=marked_cnt))

    Marking.objects.bulk_create(markings)
    print('{} markings has been created'.format(len(markings)))