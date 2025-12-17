accounts → identity & roles
apis → API publishing, endpoints, keys
marketplace → browse/search APIs
billing → subscriptions & payments
analytics → usage tracking
adminpanel → internal control
common → shared logic

.env
postgres_url

python-dotenv
psycopg2
dj-database-url

import os
from pathlib import Path
from dotenv import load_dotenv
import dj_database_url

load_dotenv()

DATABASES = {
'default': dj_database_url.parse(
os.getenv('POSTGRESQL_URI'),
conn_max_age=600,
)
}

python manage.py shell
paste
from django.db import connection
with connection.cursor() as cursor:
cursor.execute("SELECT VERSION()")
print(cursor.fetchone())

shell

> > > from django.db import connection
> > > with connection.cursor() as cursor:
> > > ... cursor.execute("SELECT VERSION()")
> > > ... print(cursor.fetchone())
> > > ...
> > > ('PostgreSQL 17.7 on x86_64-pc-linux-gnu, compiled by gcc (GCC) 15.2.1 20251022 (Red Hat 15.2.1-3), 64-bit',)

Header Standard (Lock This)

All API consumers must send:

X-API-KEY: <key>

REQUIRED HEADER (Frontend / Consumer)

Once added, every API call must include:

X-API-KEY: <generated_key>
Authorization: Bearer <jwt_token>   (optional)