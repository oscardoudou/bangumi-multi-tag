from subjects.api.serializers import MarkingSerializer
from subjects.api.views import cat_choices
from testing.testcases import TestCase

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
        # book0: tag0(1)                            votes:1
        # book1: tag0(4)  tag1(2)                   votes:2
        # book2: tag0(9)  tag1(6)  tag2(3)          votes:3
        # book3: tag0(16) tag1(12) tag2(8) tag3(4)  votes:4

    def test_list(self):
        self._test_required_params()
        self._test_valid_query()
        self._test_single_tag_list()
        self._test_multi_tags_list()

    def _test_single_tag_list(self):
        # single tag search
        tags_length = len(self.tags)
        single_tag_queries = ['tags=tag{}&cat=1'.format(i)
                              for i in range(tags_length)]
        for i in range(tags_length):
            url = SUBJECT_LIST_URL.format(single_tag_queries[i])
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            subjects = response.data['results']['subjects']
            # tag0 matches all subjects while tag3 has 1 match only
            self.assertEqual(len(subjects), tags_length-i)
            # reverse the result set which is sorted on votes by default
            subjects = subjects[::-1]
            for j in range(tags_length-i):
                self.assertEqual(subjects[j]['id'], self.subjects[i:][j].id)

    def _test_multi_tags_list(self):
        multi_tags_query = 'tags=tag0 tag1 tag2&cat=1'
        url = SUBJECT_LIST_URL.format(multi_tags_query)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        subjects = response.data['results']['subjects']
        self.assertEqual(len(subjects), 2)
        self.assertEqual(subjects[0]['id'], self.subjects[3].id)
        self.assertEqual(subjects[1]['id'], self.subjects[2].id)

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

    def test_pagination_list(self):
        # verify page1
        page_size = 2
        page_query = 'tags=tag0 tag1&cat=1&size={}'.format(page_size)
        url = SUBJECT_LIST_URL.format(page_query)
        response = self.client.get(url)
        data = response.data
        subjects = data['results']['subjects']
        self.assertEqual(data['total_results'], 3)
        self.assertEqual(data['total_pages'], 2)
        self.assertEqual(data['page_number'], 1)
        self.assertEqual(data['has_next_page'], True)
        self.assertEqual(len(subjects), page_size)
        self.assertEqual(subjects[0]['id'], self.subjects[3].id)
        self.assertEqual(subjects[1]['id'], self.subjects[2].id)
        # verify marking
        marking = MarkingSerializer(self.subjects[3].marking_set, many=True).data
        for i in range(len(subjects[0]['tags'])):
            self.assertEqual(subjects[0]['tags'][0]['tag_name'], marking[0]['tag_name'])
            self.assertEqual(subjects[0]['tags'][0]['count'], marking[0]['count'])

        # verify tag_cloud
        tag_cloud = data['results']['tag_cloud']
        self.assertEqual(len(tag_cloud), 4)
        self.assertEqual(tag_cloud[0][0], 'tag0')
        self.assertEqual(tag_cloud[1][0], 'tag1')
        self.assertEqual(tag_cloud[2][0], 'tag2')
        self.assertEqual(tag_cloud[3][0], 'tag3')
        self.assertEqual(tag_cloud[0][1], 2)
        self.assertEqual(tag_cloud[1][1], 2)
        self.assertEqual(tag_cloud[2][1], 2)
        self.assertEqual(tag_cloud[3][1], 1)

        # verify page2
        page_number = 2
        page_query = 'tags=tag0 tag1&cat=1&size={}&page={}'.format(page_size, page_number)
        url = SUBJECT_LIST_URL.format(page_query)
        response = self.client.get(url)
        data = response.data
        subjects = data['results']['subjects']
        self.assertEqual(data['total_results'], 3)
        self.assertEqual(data['total_pages'], 2)
        self.assertEqual(data['page_number'], 2)
        self.assertEqual(data['has_next_page'], False)
        self.assertEqual(len(subjects), data['total_results'] - (page_number-1) * page_size)
        self.assertEqual(subjects[0]['id'], self.subjects[1].id)
