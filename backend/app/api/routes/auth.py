from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt
from typing import Optional

from app.core.config import settings
from app.schemas.schemas import UserCreate, UserResponse, Token, TokenData
from app.models.models import User
from app.api.deps import get_db

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/login")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="인증 정보가 유효하지 않습니다",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        print(f"🔍 JWT 토큰 검증 시작...")
        print(f"🎫 받은 토큰: {token[:50]}...{token[-10:]}")
        
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        print(f"🔓 JWT 디코딩 성공, 페이로드: {payload}")
        
        student_id: str = payload.get("sub")
        is_admin_from_token: bool = payload.get("is_admin", False)
        
        print(f"📋 토큰에서 추출한 정보:")
        print(f"   - student_id: {student_id}")
        print(f"   - is_admin: {is_admin_from_token} (타입: {type(is_admin_from_token)})")
        
        if student_id is None:
            print("❌ 토큰에 sub (student_id) 정보가 없습니다")
            raise credentials_exception
            
        token_data = TokenData(student_id=student_id, is_admin=is_admin_from_token)
        print(f"🎯 TokenData 생성: student_id={token_data.student_id}, is_admin={token_data.is_admin}")
        
    except JWTError as e:
        print(f"❌ JWT 토큰 디코딩 실패: {e}")
        raise credentials_exception
    
    print(f"🔍 데이터베이스에서 사용자 조회: {token_data.student_id}")
    user = db.query(User).filter(User.student_id == token_data.student_id).first()
    if user is None:
        print(f"❌ 데이터베이스에서 사용자를 찾을 수 없습니다: {token_data.student_id}")
        raise credentials_exception
    
    print(f"✅ 데이터베이스에서 사용자 발견:")
    print(f"   - ID: {user.id}")
    print(f"   - student_id: {user.student_id}")
    print(f"   - name: {user.name}")
    print(f"   - is_admin: {user.is_admin} (타입: {type(user.is_admin)})")
    
    return user

async def get_current_admin(current_user: User = Depends(get_current_user)):
    print(f"🔐 관리자 권한 확인 시작...")
    print(f"👤 현재 사용자: {current_user.student_id}")
    print(f"🔑 is_admin 값: {current_user.is_admin} (타입: {type(current_user.is_admin)})")
    
    if not current_user.is_admin:
        print(f"❌ 관리자 권한 없음! is_admin={current_user.is_admin}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="권한이 없습니다. 관리자만 접근할 수 있습니다."
        )
    
    print(f"✅ 관리자 권한 확인됨!")
    return current_user

@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    try:
        print(f"🚀 Login attempt received: username={form_data.username}")
        print(f"Request headers received in login endpoint")
        
        # 학번과 이름으로 사용자 확인 또는 생성
        user = db.query(User).filter(User.student_id == form_data.username).first()
        
        if not user:
            # 새 사용자 생성
            print(f"👤 Creating new user: {form_data.username} / {form_data.password}")
            
            # admin 사용자인 경우 관리자 권한 부여
            is_admin_user = form_data.username.lower() == "admin"
            
            user = User(
                student_id=form_data.username,
                name=form_data.password,  # 이름을 password 필드로 받음
                is_admin=is_admin_user  # admin 사용자면 관리자 권한 부여
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"✅ New user created: {user.student_id}, is_admin: {user.is_admin}")
        elif user.name != form_data.password:
            # 이름이 다르면 업데이트
            print(f"🔄 Updating user name: {user.name} -> {form_data.password}")
            user.name = form_data.password
            
            # admin 사용자인 경우 관리자 권한 확인 및 부여
            if form_data.username.lower() == "admin" and not user.is_admin:
                print(f"🔑 Setting admin privileges for user: {user.student_id}")
                user.is_admin = True
                
            db.commit()
            db.refresh(user)
        else:
            # 기존 사용자, admin인 경우 관리자 권한 확인
            if form_data.username.lower() == "admin" and not user.is_admin:
                print(f"🔑 Setting admin privileges for existing user: {user.student_id}")
                user.is_admin = True
                db.commit()
                db.refresh(user)
        
        # 사용자 정보 확인 로그
        print(f"🔍 User info before token creation:")
        print(f"   - student_id: {user.student_id}")
        print(f"   - name: {user.name}")
        print(f"   - is_admin: {user.is_admin}")
        
        # Admin 사용자 강제 패치 - JWT 토큰에 is_admin: false 문제 해결
        is_admin_for_token = user.is_admin
        if user.student_id.lower() == "admin":
            print(f"🔧 Admin 사용자 감지! 강제로 is_admin을 True로 설정합니다.")
            is_admin_for_token = True
            
            # 데이터베이스에서도 확실히 설정되어 있는지 확인
            if not user.is_admin:
                print(f"⚠️ 데이터베이스에서 admin 사용자의 is_admin이 False로 되어 있습니다. 수정 중...")
                user.is_admin = True
                db.commit()
                db.refresh(user)
                print(f"✅ 데이터베이스 수정 완료: is_admin = {user.is_admin}")
        
        print(f"🎟️ 최종 토큰용 is_admin 값: {is_admin_for_token}")
        
        # JWT 토큰 생성
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        token_data = {"sub": user.student_id, "is_admin": is_admin_for_token}
        print(f"🎟️ Token data being encoded: {token_data}")
        
        access_token = create_access_token(
            data=token_data,
            expires_delta=access_token_expires
        )
        
        print(f"✅ Login successful for user: {user.student_id}")
        print(f"🔑 Token contains is_admin: {is_admin_for_token}")
        
        return {"access_token": access_token, "token_type": "bearer"}
    except Exception as e:
        print(f"❌ Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"로그인 처리 중 오류가 발생했습니다: {str(e)}"
        )

@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    print(f"👤 Profile request for user: {current_user.student_id}")
    print(f"🔐 User is_admin status: {current_user.is_admin}")
    return current_user 