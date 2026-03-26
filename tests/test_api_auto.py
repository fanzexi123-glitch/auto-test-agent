"""
接口自动化测试套件
目标 API: https://jsonplaceholder.typicode.com
框架: pytest + requests
"""
import random
import string
import pytest
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"


def random_str(length=6):
    """生成随机字符串，避免数据冲突"""
    return "".join(random.choices(string.ascii_lowercase, k=length))


# ─────────────────────────────────────────────
# 1. GET /posts — 列表接口
# ─────────────────────────────────────────────
class TestGetPosts:
    def test_get_posts_returns_200(self):
        """正常获取帖子列表，期望 200"""
        resp = requests.get(f"{BASE_URL}/posts")
        assert resp.status_code == 200, f"期望 200，实际 {resp.status_code}"

    def test_get_posts_returns_list(self):
        """返回结果应为非空数组"""
        resp = requests.get(f"{BASE_URL}/posts")
        data = resp.json()
        assert isinstance(data, list), "返回数据类型应为 list"
        assert len(data) > 0, "帖子列表不应为空"

    def test_get_posts_item_has_required_fields(self):
        """每条帖子应包含必要字段"""
        resp = requests.get(f"{BASE_URL}/posts")
        first = resp.json()[0]
        for field in ("id", "userId", "title", "body"):
            assert field in first, f"缺少字段: {field}"

    def test_get_posts_filter_by_userid(self):
        """通过 userId 过滤帖子"""
        resp = requests.get(f"{BASE_URL}/posts", params={"userId": 1})
        assert resp.status_code == 200
        data = resp.json()
        assert all(p["userId"] == 1 for p in data), "过滤结果中存在非 userId=1 的数据"


# ─────────────────────────────────────────────
# 2. GET /posts/{id} — 详情接口
# ─────────────────────────────────────────────
class TestGetPostById:
    def test_get_post_valid_id(self):
        """获取存在的帖子，期望 200"""
        resp = requests.get(f"{BASE_URL}/posts/1")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == 1

    def test_get_post_not_found(self):
        """获取不存在的帖子，期望 404"""
        resp = requests.get(f"{BASE_URL}/posts/99999")
        assert resp.status_code == 404, f"期望 404，实际 {resp.status_code}"

    def test_get_post_boundary_id_100(self):
        """边界值：最大有效 ID=100"""
        resp = requests.get(f"{BASE_URL}/posts/100")
        assert resp.status_code == 200
        assert resp.json()["id"] == 100

    def test_get_post_boundary_id_101(self):
        """边界值：超出范围的 ID=101，期望 404"""
        resp = requests.get(f"{BASE_URL}/posts/101")
        assert resp.status_code == 404


# ─────────────────────────────────────────────
# 3. POST /posts — 创建帖子
# ─────────────────────────────────────────────
class TestCreatePost:
    def test_create_post_returns_201(self):
        """正常创建帖子，期望 201"""
        payload = {
            "title": f"Test title {random_str()}",
            "body": f"Test body {random_str(10)}",
            "userId": 1,
        }
        resp = requests.post(f"{BASE_URL}/posts", json=payload)
        assert resp.status_code == 201, f"期望 201，实际 {resp.status_code}"

    def test_create_post_returns_id(self):
        """创建后返回体应包含 id 字段"""
        payload = {"title": "auto", "body": "auto body", "userId": 1}
        resp = requests.post(f"{BASE_URL}/posts", json=payload)
        data = resp.json()
        assert "id" in data, "返回体缺少 id 字段"

    def test_create_post_fields_echoed(self):
        """返回体应回显提交的字段"""
        title = f"title_{random_str()}"
        payload = {"title": title, "body": "some body", "userId": 2}
        resp = requests.post(f"{BASE_URL}/posts", json=payload)
        data = resp.json()
        assert data.get("title") == title
        assert data.get("userId") == 2

    def test_create_post_empty_body(self):
        """发送空 body 应返回 201（JSONPlaceholder 宽松策略）"""
        resp = requests.post(f"{BASE_URL}/posts", json={})
        # JSONPlaceholder 对空体也返回 201
        assert resp.status_code == 201


# ─────────────────────────────────────────────
# 4. PUT /posts/{id} — 全量更新
# ─────────────────────────────────────────────
class TestUpdatePost:
    def test_put_post_returns_200(self):
        """PUT 更新存在的帖子，期望 200"""
        payload = {
            "id": 1,
            "title": f"updated_{random_str()}",
            "body": "updated body",
            "userId": 1,
        }
        resp = requests.put(f"{BASE_URL}/posts/1", json=payload)
        assert resp.status_code == 200

    def test_put_post_title_updated(self):
        """验证 PUT 后返回体中 title 已更新"""
        new_title = f"new_title_{random_str()}"
        payload = {"id": 1, "title": new_title, "body": "b", "userId": 1}
        resp = requests.put(f"{BASE_URL}/posts/1", json=payload)
        assert resp.json().get("title") == new_title


# ─────────────────────────────────────────────
# 5. DELETE /posts/{id} — 删除
# ─────────────────────────────────────────────
class TestDeletePost:
    def test_delete_post_returns_200(self):
        """DELETE 存在的帖子，期望 200"""
        resp = requests.delete(f"{BASE_URL}/posts/1")
        assert resp.status_code == 200

    def test_delete_post_returns_empty_body(self):
        """DELETE 成功后返回空对象 {}"""
        resp = requests.delete(f"{BASE_URL}/posts/1")
        assert resp.json() == {}, f"期望空对象，实际: {resp.json()}"


# ─────────────────────────────────────────────
# 6. GET /users — 用户模块
# ─────────────────────────────────────────────
class TestGetUsers:
    def test_get_users_returns_200(self):
        resp = requests.get(f"{BASE_URL}/users")
        assert resp.status_code == 200

    def test_get_users_non_empty(self):
        data = requests.get(f"{BASE_URL}/users").json()
        assert len(data) > 0

    def test_get_user_by_id(self):
        resp = requests.get(f"{BASE_URL}/users/1")
        assert resp.status_code == 200
        assert resp.json()["id"] == 1

    def test_get_user_has_email(self):
        """用户对象应包含 email 字段"""
        user = requests.get(f"{BASE_URL}/users/1").json()
        assert "email" in user, "用户对象缺少 email 字段"
