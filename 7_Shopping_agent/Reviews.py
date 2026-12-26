import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'store.db')

def get_products_review(product_id : int) -> dict: 
    """ Get reviews for a specific product from the database. """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT AVG(rating), COUNT(*) FROM reviews WHERE product_id = ?", (product_id,))
    reviews = cursor.fetchone()
    conn.close()
    
    avg_rating = round(reviews[0], 2) if reviews[0] is not None else 0
    count = reviews[1] if reviews else 0
    
    return {"product_id": product_id, "average_rating": avg_rating, "review_count": count}


def get_ratings_for_product(product_id: list[int]) -> list[dict]:
    """ Return ratings for a list of product IDs """
    if not product_id:
        return []
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    placeholders = ', '.join('?' for _ in product_id)
    cursor.execute(f"""SELECT product_id, AVG(rating), COUNT(*) 
                   FROM reviews WHERE product_id IN 
                   ({placeholders}) GROUP BY product_id""", product_id )
    
    rows = cursor.fetchall()
    conn.close()
    
    ratings_map = {row[0]: {"average_rating": round(row[1], 2) 
                            if row[1] is not None else 0, 
                            "review_count": row[2]} 
                   for row in rows}
    
    return [{
        "product_id": pid,
        "average_rating": ratings_map.get(pid, {"average_rating": 0})["average_rating"],
        "review_count": ratings_map.get(pid, {"review_count": 0})["review_count"]
    } for pid in product_id]
    
if __name__ == "__main__":
    #Single product 
    result = get_products_review(1)
    print(result)
    
    #multiple products
    result = get_ratings_for_product([1, 2, 3])
    for r in result:
        print(f"Product ID: {r['product_id']}, Average Rating: {r['average_rating']}, Review Count: {r['review_count']}")