In this folder is sales.csv, an export from our shop. Build a sales dashboard from it in one file, index.html. Plain HTML, CSS and JavaScript, no libraries, no network, charts drawn by your own code. It must open by double click in current Chrome, so put the data into the file.

About the data: one line is one order line. Amount is quantity x unit_price x (1 - discount). Lines with status "cancelled" do not count anywhere. Lines with status "refunded" count as negative revenue and their quantity does not count as sold. The export contains some exact duplicate lines (every field the same): count each only once. Region names are written in different ways (case, spaces around them): treat them as one.

What the page shows:
- Four numbers: net revenue, number of orders (different order_id with at least one completed line), units sold, average order value (net revenue divided by orders). Each also shows the change against the previous period of the same length, or a dash if there is no earlier data.
- A line chart of net revenue by month with axes, readable labels and a tooltip on hover.
- A bar chart of net revenue by category, sorted from the largest.
- A table of the top 10 products by net revenue: product, category, units, revenue, share of the total. Clicking a column header sorts it.
- Filters: date from and to, region, category. They change everything on the page together. A reset button. The filters are kept in the address (hash), so that a reload shows the same view.
- A button that downloads the table as CSV.

How it looks: a calm, finished product for a shop owner, not a demo. Clear order of importance, aligned numbers, contrast that passes WCAG AA, light and dark by system setting, usable at 375 px width without the page scrolling sideways. If the filters leave nothing, say so instead of drawing empty charts.

Money is shown in euros with two decimals in the four numbers and the table. For my tests use these data-testid values: kpi-revenue, kpi-orders, kpi-units, kpi-aov (the element holding only the main number), chart-month, chart-category, top-table (a table element), filter-from, filter-to (date inputs), filter-region, filter-category (select elements; the first option means all), reset, export, empty (the message when nothing is left).
