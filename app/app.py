from flask import Flask, jsonify, request
from db import get_connection

app = Flask(__name__)

@app.get("/")
def home():
    return jsonify({
        "status": "OK - Home",
        "api": "Flask API"
        }), 200


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.get("/books")
def list_books():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM books ORDER BY id DESC")
            books = cursor.fetchall()
        return jsonify(books), 200
    finally:
        conn.close()


@app.get("/books/<int:book_id>")
def get_book(book_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
            book = cursor.fetchone()
        if not book:
            return jsonify({"error": "Book not found"}), 404
        return jsonify(book), 200
    finally:
        conn.close()


@app.post("/books")
def create_book():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    author = (data.get("author") or "").strip()
    published_year = data.get("published_year")

    if not title or not author:
        return jsonify({"error": "title and author are required"}), 400

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO books (title, author, published_year)
                VALUES (%s, %s, %s)
                """,
                (title, author, published_year),
            )
            new_id = cursor.lastrowid
            cursor.execute("SELECT * FROM books WHERE id = %s", (new_id,))
            created = cursor.fetchone()
        conn.commit()
        return jsonify(created), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


@app.put("/books/<int:book_id>")
def update_book(book_id):
    data = request.get_json(silent=True) or {}
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
            existing = cursor.fetchone()
            if not existing:
                return jsonify({"error": "Book not found"}), 404

            title = data.get("title", existing["title"])
            author = data.get("author", existing["author"])
            published_year = data.get("published_year", existing["published_year"])

            if not str(title).strip() or not str(author).strip():
                return jsonify({"error": "title and author cannot be empty"}), 400

            cursor.execute(
                """
                UPDATE books
                SET title = %s, author = %s, published_year = %s
                WHERE id = %s
                """,
                (str(title).strip(), str(author).strip(), published_year, book_id),
            )
            cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
            updated = cursor.fetchone()
        conn.commit()
        return jsonify(updated), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


@app.delete("/books/<int:book_id>")
def delete_book(book_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM books WHERE id = %s", (book_id,))
            if cursor.rowcount == 0:
                return jsonify({"error": "Book not found"}), 404
        conn.commit()
        return jsonify({"message": "Book deleted"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
