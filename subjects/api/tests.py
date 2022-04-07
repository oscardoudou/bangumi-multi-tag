from subjects.api.views import cat_choices
from utils.tests import TestCase

SUBJECT_LIST_URL = '/api/subjects/?{}'


class SubjectAPITests(TestCase):
    def setUp(self):
        self.subjects = [
            self.create_subject(cat=1, name='subject{}'.format(i))
            for i in range(4)
        ]
        self.tags = [
            self.create_tag(cat=1, name='tag{}'.format(i))
            for i in range(4)
        ]

        for i in range(len(self.subjects)):
            for j in range(0, 1+i):
                self.create_marking(subject=self.subjects[i], tag=self.tags[j],
                                    count=(i+1)*(i-j+1))
            self.subjects[i].votes = 1+i
            self.subjects[i].save()
        print(self.subjects)
        # book0: tag0(1)
        # book1: tag0(4)  tag1(2)
        # book2: tag0(9)  tag1(6)  tag2(3)
        # book3: tag0(16) tag1(12) tag2(8) tag3(4)

    def test_list(self):
        self._test_required_params()
        self._test_valid_query()
        tags_length = len(self.tags)
        single_tag_queries = ['tags=tag{}&cat=1'.format(i)
                              for i in range(tags_length)]
        for i in range(tags_length):
            url = SUBJECT_LIST_URL.format(single_tag_queries[i])
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            subjects = response.data['results']['subjects']
            print(subjects)
            # tag0 matches all subjects while tag3 has 1 match only
            self.assertEqual(len(subjects), tags_length-i)
            # reverse the result set which is sorted on votes by default
            subjects = subjects[::-1]
            for j in range(tags_length-i):
                self.assertEqual(subjects[j]['id'], self.subjects[i:][j].id)

    def _test_required_params(self):
        url = SUBJECT_LIST_URL.format('')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['message'],
                         'missing {} in request'.format('tags,cat'))

        url = SUBJECT_LIST_URL.format('tags=tag0')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['message'],
                         'missing {} in request'.format('cat'))

        url = SUBJECT_LIST_URL.format('cat=1')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['message'],
                         'missing {} in request'.format('tags'))

    def _test_valid_query(self):
        url = SUBJECT_LIST_URL.format('cat=1&tags=')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['message'], 'tags can not be empty')

        url = SUBJECT_LIST_URL.format('cat=5&tags=tag0')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['message'],
                         'cat is not one of valid cat: {}'.format(cat_choices))
