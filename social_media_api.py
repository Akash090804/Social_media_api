import time
from fastapi import FastAPI, HTTPException,Response , status,Depends
from fastapi.params import Body
from random import randrange
from .post_model import Post
import psycopg2
from psycopg2.extras import RealDictCursor
import time 
from . import models
from .database import engine,get_db
from sqlalchemy.orm import Session


models.Base.metadata.create_all(bind=engine)

app = FastAPI() ## Object instantiation of FastAPI class

## database connection would be here
while True:
    try:
      conn = psycopg2.connect(host='localhost',database='fastapi',user='postgres',password='1471',cursor_factory=RealDictCursor) ## connecting to db   , cursor_factory=RealDictCursor to get dictionary output(To get column names with values)
      cursor = conn.cursor()
      print("Database connection was successful..")
      break

    except Exception as e:
       print("Connection to database failed")
       print("Error:",e)
       time.sleep(3)

    
    

my_posts =[{"title":"title of post 1","content":"content of post 1","id":1},
           {"title":"Favourite post about food","content":"i like pizza more than hotdog ","id":2},
           {"title":"title of post 3","content":"content of post 3","id":3}
           ]


@app.get("/")
def root():
    return {"message": "Welcome to the Social Media API !!"}

@app.get('/sqlalchemy')
def test_posts(db:Session = Depends(get_db)):
    posts = db.query(models.Post).all()
    
    return {"status": posts}
    

@app.get("/posts")
def get_posts():
    cursor.execute("""SELECT * FROM posts""")
    posts = cursor.fetchall()
    return {"data": posts}

@app.post("/posts",status_code=status.HTTP_201_CREATED)
def create_post(post:Post=Body(...),db:Session = Depends(get_db)):
    # post_dict = post.model_dump()  # to convert Pydantic model to dictionary
    # post_dict["id"] = randrange(0,1000000)
    # my_posts.append(post_dict)
    # cursor.execute(f"INSERT INTO posts (title,content,published) VALUES ({post.title},{post.content},{post.published}) RETURNING *") --> This is prone to SQL injection attack and is not safe to use so we use placeholders.
   
   
    # cursor.execute("""INSERT INTO posts(title,content,published) VALUES (%s ,%s,%s) RETURNING * """,(post.title,post.content,post.published))
    # new_post = cursor.fetchone()
    # conn.commit()  # to save changes to database
    # return {"data": new_post}
    
    new_post=models.Post(**post.model_dump()) #unpaking post model data
    db.add(new_post)
    db.commit()
    db.refresh(new_post)

@app.get("/posts/{id}")  # id is a path parameter.. 
def get_post(id:int,response:Response,db:Session = Depends(get_db)):
    # cursor.execute("""SELECT * FROM posts WHERE id = %s """,(str(id),))
    # post = cursor.fetchone()
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"post with id: {id} was not found")
    return {"post details": post}
           
    # for post in my_posts:
    #     if post[id] == id:
    #         return {"post details": post}
    #     else:
    #         # response.status_code = status.HTTP_404_NOT_FOUND
    #         # return {"message": f"post with id: {id} was not found"}
    #         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
    #                             detail=f"post with id: {id} was not found")
        
    
@app.delete("/posts/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id:int,db:Session = Depends(get_db)):
    # cursor.execute(""" DELETE FROM posts WHERE id = %s RETURNING *""",(str(id),))
    # deleted_post = cursor.fetchone()
    # conn.commit()
    deleted_post = db.query(models.Post).filter(models.Post.id == id)
    if deleted_post.first() == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"post with id: {id} was not found")
    deleted_post.delete(synchronize_session=False)
    db.commit()
        
    return Response(status_code=status.HTTP_404_NO_CONTENT)    
    # for index,post in enumerate(my_posts):
    #     if post["id"] == id:
    #         my_posts.pop(index)
    #         return Response(status_code=status.HTTP_204_NO_CONTENT,detail=f"post with id: {id} has been deleted")
    #     else:
    #         return Response(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id: {id} was not found")
        
def find_index_post(id):
    for index,post in enumerate(my_posts):
        if post["id"] == id:
            return index

@app.put("/posts/{id}")
def update_post(id:int,post:Post,db:Session = Depends(get_db)):
    # cursor.execute("""UPDATE posts SET title = %s,content = %s,published = %s""",(str(post.title),str(post.content),str(post.published))
    #                + " WHERE id = %s RETURNING *",(str(id),))
    # updated_post = cursor.fetchone()
    # conn.commit()
    
    post_query = db.query(models.Post).filter(models.Post.id == id)
    post = post_query.first()
    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id} was not found")
    post_query.update(post.model_dump(),synchronize_session=False)
    db.commit()
    updated_post = post_query.first()
    return {"data": updated_post}

    # index = find_index_post(id)
    # if index == None:
    #     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id} was not found")
    # post_dict = post.model_dump()
    # post_dict["id"] = id
    # my_posts[index] = post_dict
    # return {"data": post_dict}

## To run the app: uvicorn social_media_api:app --reload
## basic crud operations implemented: create, read, update, delete
## Post model created using Pydantic in post_model.py file
## End of file demo_fastapi/social_media_api.py


