import unittest,sqlite3,tempfile
import support,hiring
class CoreTests(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(':memory:'); self.c.row_factory=sqlite3.Row
        self.c.execute('create table tickets(id text primary key,customer text,title text,description text,category text,priority text,status text,notes text)')
        self.c.execute('create table applications(id text primary key,email text unique,payload text,created text)')
    def tearDown(self): self.c.close()
    def test_ticket_lifecycle(self):
        id=support.create_ticket(self.c,'a@example.com','Late order','Order late','Delivery','Normal')
        support.update_ticket(self.c,'a@example.com',id,'Customer followed up')
        support.escalate(self.c,'a@example.com',id,'Needs a person')
        self.assertEqual(support.get_ticket(self.c,'a@example.com',id)['status'],'Escalated')
        self.assertIsNone(support.get_ticket(self.c,'other@example.com',id))
    def test_hiring_duplicate(self):
        p=dict(name='Test',email='test@example.com',phone='1234567890',portfolio='https://example.com/me',role='Designer',fit='I build prototypes')
        hiring.submit(self.c,p)
        with self.assertRaises(ValueError): hiring.submit(self.c,p)
    def test_invalid_email(self):
        with self.assertRaises(ValueError): hiring.submit(self.c,dict(name='A',email='bad',phone='1234567890',portfolio='https://example.com',role='A',fit='A'))
