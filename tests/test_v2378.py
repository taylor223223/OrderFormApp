"""2.37.8: Products tab - one line per product (item #), its sizes as buttons."""
import os
import tempfile

from orderapp import create_app


def test_same_item_different_lengths_is_one_product():
    a = create_app(db_path=os.path.join(tempfile.mkdtemp(), "t.db"), testing=True, demo=True)
    with a.app_context():
        from orderapp.company_db import company_key
        from orderapp.db import q, x
        from orderapp.order_insights import condensed
        cid = q("SELECT id, name FROM customers LIMIT 1", one=True)
        key = company_key(cid["name"])
        memos = [("2026-07-09", "A1", '62-1/4" X 2" White Ribbed Vertical Slat (110 slats at 5.1875\' each = 570.625 total feet) *Shop'),
                 ("2024-07-23", "A2", '62-1/4" X 2" White Ribbed Vertical Slat (110 slats at 5.19\' each = 570.90 total feet)'),
                 ("2024-05-21", "A3", '62 1/4" X 2" White Ribbed Vertical Slat (150 slats at 5.18\' each = 778 total feet)'),
                 ("2024-09-11", "A4", '80" X 2" White Ribbed Vertical Slat (110 slats at 6.67\' each = 733.7 total feet)')]
        for dt, inv, memo in memos:
            x("INSERT INTO co_docs(doc_type,num,doc_date,customer,cust_key) VALUES('Invoice',?,?,?,?)", (inv, dt, cid["name"], key))
            did = q("SELECT id FROM co_docs WHERE num=?", (inv,), one=True)["id"]
            x("INSERT INTO co_lines(doc_id,item_no,item_desc,memo,category,qty,price,amount) VALUES(?,?,?,?,?,?,?,?)",
              (did, "240415", "Vertical Slat", memo, "Vertical Blinds", 500, 0.23, 115))
        rows = [r for r in condensed(cid["id"]) if r["item_no"] == "240415"]
    assert len(rows) == 1
    r = rows[0]
    assert r["desc"] == "White Ribbed Vertical Slat" and r["orders"] == 4
    assert [v["label"] for v in r["sizes"]] == ['62-1/4" x 2"', '80" x 2"'] and r["sizes"][0]["orders"] == 3
    html = a.test_client().get(f"/customers/{cid['id']}?tab=products").get_data(as_text=True)
    assert html.count('name="desc_') >= 2 and "szchip" in html
