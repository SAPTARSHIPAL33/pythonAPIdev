from fastapi import FastAPI, Response, status,HTTPException, Depends,APIRouter
from sqlalchemy.orm import Session
from ..database import get_db, base
from .. import model,utils,schemas,oauth
from typing import List, Optional
# from fastapi.params import Body


router=APIRouter(
    tags=["POSTS"]
)
@router.get("/")     #"/" --- path parameter
def root():       #async is totally optional but it is used where to handle multiple request simultaneously
    return ("This is my social media web server")

#this is the feed of social media
@router.get("/posts",response_model=List[schemas.PostOut])
def feed(db: Session=Depends(get_db),user:int=Depends(oauth.get_the_user),limit:int=10,skip:int=0, search:Optional[str]=""):
    # post=db.query(model.Post).filter(model.Post.content.contains(search)).limit(limit).offset(skip).all()
    # #cursor.execute("SELECT * from posts") #to write a single line command we use "", but to write a multiple line command we use """ """"
    # #posts=cursor.fetchall()
    posts = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()
    return posts

#we should have a field to post anything like title, content caption 
#but here we simply writting body so there is no proper field maintained as a result everything that will be written will be involved here so we
# are moving to the mext part of code where field for the post is mentioned 
# @app.post("/publish")
# def create(payload: dict=Body(...)):
#     print (payload)
#     return (f"title: {payload["Title"]} , content: {payload["Caption"]} ")

#creating a post
# @app.post("/posts",status_code=status.HTTP_201_CREATED)
# def create(post:Post):
#     post_dict=post.dict()
#     post_dict["id"]=randrange(0,100000000)
#     my_post.append(post_dict)
#     # print(post)          #pydantic type
#     # print(post.dict())   #convert pydantic type to dictionary type
#     print(my_post)
#     return {"Response": "Post uploaded"}
@router.get("/getPost",response_model=List[schemas.response])
def get_your_post(db: Session=Depends(get_db),user:int=Depends(oauth.get_the_user)):
    post=db.query(model.Post).filter(model.Post.owner_id==user.id).all()
    if post is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Check your credentials")
    # cursor.execute("SELECT * from posts") #to write a single line command we use "", but to write a multiple line command we use """ """"
    # posts=cursor.fetchall()
    return(post)
@router.post("/posts",status_code=status.HTTP_201_CREATED,response_model=schemas.response)
def create(post:schemas.postCreate,db:Session=Depends(get_db),user:int=Depends(oauth.get_the_user)):
    # cursor.execute("""Insert into posts (title,content, published) values (%s,%s,%s) returning *""",
    #                                         (post.title, post.content, post.published))   #prevents from sql injection if the user puts some command as title
    # new_post=cursor.fetchone()      #returning the last row because returning is used in the previous line. if returing is not used then it will return no result to fetch
    # conn.commit()         #ADDS INTO THE POSTGRESQL DATABASE 
    # print (user)
    new_post=model.Post(owner_id=user.id, **post.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

# @app.get("/posts/latest")
# def latest_post():
#     return my_post[-1]

#getting a specific post
@router.get("/posts/{id}",response_model=schemas.response)
def get_post(id:int,db:Session=Depends(get_db),user:int=Depends(oauth.get_the_user)): #, response: Response):   # id:int----I want the id to be integer
    # cursor.execute("SELECT * FROM  posts WHERE id=(%s)",(str(id)))
    # post=cursor.fetchone()
    post=db.query(model.Post).filter(model.Post.id==id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Result not")
        # # response.status_code=404---- not used because we have to memorise all the error code for this approach
        # response.status_code=status.HTTP_404_NOT_FOUND
        # return ({"message":"result not found"})
    return (post)

@router.delete("/posts/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete(id:int,db:Session=Depends(get_db),user:int=Depends(oauth.get_the_user)):
    del_post=db.query(model.Post).filter(model.Post.id==id)

    # # idx=find_idx(id)
    # cursor.execute("DELETE FROM posts WHERE id=%s returning *",(str(id)))
    # del_post=cursor.fetchone()
    # conn.commit()
    if del_post.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No such post")
    # my_post.pop(idx)
    if del_post.first().owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail= "You are not allowed to access this post")
    del_post.delete()
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.put("/posts/{id}")
def update(id:int, post:schemas.postCreate, db:Session=Depends(get_db), response_model=schemas.response, user:int=Depends(oauth.get_the_user)):
    # cursor.execute (("UPDATE posts SET title=%s,content=%s , published=%s WHERE id=%s returning*"),(post.title,post.content,post.published,(str(id))) )
    # updated_post=cursor.fetchone()
    # conn.commit()
    updated_post=db.query(model.Post).filter(model.Post.id==id)
    if updated_post.first is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="No such id exists")
    if updated_post.first().owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail= "You are not allowed to access this post")
    updated_post.update(updated_post.dict())
    db.commit()
    ## post_dict=post.dict()
    ## post_dict["id"]=id
    ## my_post[idx]=post_dict
    return updated_post