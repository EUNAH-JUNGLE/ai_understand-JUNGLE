# Day 1 - MongoDB 연결

# TODO 1. MongoDB에 접속하는 도구 가져오기
import os

from pymongo import MongoClient

# TODO 2. 내 컴퓨터의 MongoDB에 접속하기
client = MongoClient('localhost:27017')

# TODO 3. 사용할 데이터베이스와 게시글 컬렉션 정하기
db = client[os.getenv("DB_NAME", "daba")]   # DB_NAME은 테스트할 때만 다른 DB를 쓰려고
posts = db.posts