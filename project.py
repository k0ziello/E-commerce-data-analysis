import pandas as pd
import sqlite3

from matplotlib import pyplot as plt

order_items=pd.read_csv("olist_order_items_dataset.csv")
orders=pd.read_csv("olist_orders_dataset.csv")
products=pd.read_csv("olist_products_dataset.csv")
orders['order_delivered_customer_date'] = pd.to_datetime(orders['order_delivered_customer_date'])
orders['order_purchase_timestamp'] = pd.to_datetime(orders['order_purchase_timestamp'])
orders['delivery_days']=(orders["order_delivered_customer_date"]-orders["order_purchase_timestamp"]).dt.days

products["product_category_name"]=(products["product_category_name"].fillna("unknown"))

connection=sqlite3.connect("database.db")
order_items.to_sql("order_items",connection,if_exists="replace")
orders.to_sql("orders",connection,if_exists="replace")
products.to_sql("products",connection,if_exists="replace")

revenue_per_month="select round(sum(o_i.price),2) as monthly_revenue,strftime('%Y-%m',o.order_purchase_timestamp) as year_month from order_items o_i JOIN orders o on o_i.order_id=o.order_id group by year_month order by year_month"
top_5_categories="select p.product_category_name,round(sum(o_i.price),2) as revenue from products p join order_items o_i on p.product_id=o_i.product_id group by p.product_category_name order by revenue desc limit 5"
top_products="select * from (select p.product_category_name,o_i.product_id,sum(price) as total_profit,rank() over(partition by p.product_category_name order by sum(price) desc) as ranking from order_items o_i join products p on p.product_id = o_i.product_id group by p.product_id, p.product_category_name) where ranking =1"
average_delivery_time="select order_status,round(avg(delivery_days),2) as average_delivery_days from orders group by order_status order by average_delivery_days desc"
running_total_revenue = "select order_date,sum(daily_revenue) over(order by order_date) as running_total from (select date(o.order_purchase_timestamp) as order_date,sum(o_i.price) as daily_revenue from orders o join order_items o_i on o.order_id = o_i.order_id group by date(o.order_purchase_timestamp)) order by order_date"
orders_status="select order_status,round(count(*)*100/sum(count(*)) over(),2) as percentage from orders group by order_status"
highest_average_delivery_time="select product_category_name,round(avg(delivery_days),2) as average from order_items o_i join products p on p.product_id=o_i.product_id join orders o on o_i.order_id=o.order_id group by p.product_category_name"
never_sold="select p.product_id from products p left join order_items o_i on p.product_id=o_i.product_id where o_i.order_id is null group by p.product_id"
duplicates="select order_id,product_id,count(*) as duplicate_count from order_items group by order_id,product_id having count(*) >1"

df_monthly_revenue=pd.read_sql(revenue_per_month,connection)
df_monthly_revenue = df_monthly_revenue.sort_values("year_month")
df_top5_cat=pd.read_sql(top_5_categories,connection)
df_top5_cat=df_top5_cat.sort_values(by="revenue",ascending=False)
df_top=pd.read_sql(top_products,connection)
df_top = df_top.sort_values(by="total_profit", ascending=True)
df_orders_status=pd.read_sql(orders_status,connection)
df_orders_status = df_orders_status.sort_values(by="percentage", ascending=False)
df_avg_delivery_time=pd.read_sql(average_delivery_time,connection)
df_running_total_revenue=pd.read_sql(running_total_revenue,connection)
connection.close()

df_monthly_revenue.plot(kind="line",x="year_month",y="monthly_revenue", title="Monthly Revenue")
df_top5_cat.plot(kind="bar",x="product_category_name",y="revenue",title="top 5 categories", rot=45)
df_top.plot(kind="barh", title="top products",x="product_id",y="total_profit")
df_orders_status.plot(kind="bar",x="order_status",y="percentage",title="Order Status Distribution (%)",rot=45)
df_running_total_revenue.plot(kind="line",y="running_total",x="order_date",title="Running Total Revenue")
plt.tight_layout()
plt.show()