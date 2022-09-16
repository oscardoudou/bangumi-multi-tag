from testing.testcases import TestCase

TAG_LIST_URL = '/api/tags/?{}'

class TagAPITests(TestCase):
    def setUp(self):
        self.clear_cache()
        self.tags = [
            self.create_tag(cat=1, name='{}'.format('foo'[:(i+1)]))
            for i in range(len('foo'))
        ]
        tags_length = len(self.tags)
        # f: 3, fo: 2, foo: 1
        for i in range(tags_length):
            self.tags[i].count = tags_length - i
            self.tags[i].save()

    def test_list_with_prefix(self):
        url = TAG_LIST_URL.format('cat=1&prefix=fo&size=2')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        tags = response.data['results']
        self.assertEqual(response.data['total_results'], 2)
        self.assertEqual(tags[0]['name'], 'fo')
        self.assertEqual(tags[1]['name'], 'foo')
        url = TAG_LIST_URL.format('cat=1&prefix=bar&size=2')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['total_results'], 0)