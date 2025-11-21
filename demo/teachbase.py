import os

from teachbase.client import TeachbaseClient


client = TeachbaseClient(
    client_id=os.environ['TEACHBASE_CLIENT_ID'],
    client_secret=os.environ['TEACHBASE_CLIENT_SECRET'],
    base_url=os.environ.get('TEACHBASE_BASE_URL', 'https://go.teachbase.ru/'),
)
