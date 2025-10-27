import xmlrpc.client

class OdooClient:
    def __init__(self, url, db, username, password):
        self.url = url
        self.db = db
        self.username = username
        self.password = password
        self.uid = self._authenticate()

    def _authenticate(self):
        common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')
        uid = common.authenticate(self.db, self.username, self.password, {})
        if not uid:
            raise Exception("Authentication failed")
        return uid

    def search_read(self, model, domain=[], fields=[]):
        models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')
        ids = models.execute_kw(self.db, self.uid, self.password, model, 'search', [domain])
        if not ids:
            return []
        records = models.execute_kw(self.db, self.uid, self.password, model, 'read', [ids], {'fields': fields})
        return records
