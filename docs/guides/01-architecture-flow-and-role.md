# How Data Becomes a Dashboard

*Power BI Developer Guide · Document 1 of 3 · Beginner edition*

A picture-first guide: from raw data to the business user, and exactly where the Power BI developer fits.

`The big picture` · `6 steps inside Power BI` · `Import vs DirectQuery` · `Star schema` · `Sharing + security` · `Your role + path`

---

## 1. The whole story in one picture

Every company follows the same 5 steps to turn raw data into decisions. **As a Power BI developer, your work starts at step 4**: the data is already clean and waiting in a database.

![Figure 1](assets/01-architecture-flow-and-role-fig1.svg)

*Raw data → cleaned → stored → turned into reports → used for decisions*

#### You do NOT need to…

Build the pipelines or fix the source systems. That is the data engineer's job.

#### You DO need to…

Take clean data from the database and turn it into reports that answer business questions.

#### Your knowledge of ADF helps

You understand where the data comes from and when it arrives.

## 2. What you do inside Power BI: 6 simple steps

You build on your laptop in **Power BI Desktop**, then share on the website, the **Power BI Service**.

![Figure 2](assets/01-architecture-flow-and-role-fig2.svg)

*The Power BI developer's daily workflow*

| Word | Simple meaning |
|---|---|
| **Power Query** | The cleaning tool inside Power BI (like Excel's "tidy up" steps, but repeatable) |
| **Model** | How your tables are linked together |
| **DAX** | Formulas for numbers like Total Sales or Growth % (like Excel formulas, but smarter) |
| **Report / Dashboard** | The pages of charts users look at |
| **Refresh** | Power BI re-reading the database so numbers stay up to date |

## 3. How Power BI takes data from the database

### Two ways to connect

![Figure 3](assets/01-architecture-flow-and-role-fig3.svg)

*Beginners: always start with Import. Use DirectQuery only when data must be live.*

### How the tables should look: the star schema

![Figure 4](assets/01-architecture-flow-and-role-fig4.svg)

*One fact table in the middle (numbers), describing tables around it (who, what, when, where)*

> **Easy rule to remember**
>
> **Fact** = something that happened (a sale, with its amount). **Dimension** = describes it: **when** (Date), **what** (Product), **who** (Customer), **where** (Store). One dimension row links to many fact rows (1 → ∗).

## 4. How business users get the report

### Every morning: fresh data without anyone doing anything

![Figure 5](assets/01-architecture-flow-and-role-fig5.svg)

*Scheduled refresh keeps reports up to date automatically*

### Where people see it

![Figure 6](assets/01-architecture-flow-and-role-fig6.svg)

*You publish once; people open it wherever they work*

### Everyone sees only their own data

![Figure 7](assets/01-architecture-flow-and-role-fig7.svg)

*Row-Level Security (RLS): one report, different data per person*

## 5. Your role, clearly

![Figure 8](assets/01-architecture-flow-and-role-fig8.svg)

*Where you sit between the data team and the business*

### How one request becomes a dashboard

![Figure 9](assets/01-architecture-flow-and-role-fig9.svg)

*The 6-step journey of every dashboard request*

#### Example request

*"I want to see monthly sales by region, compared with last year."*

#### What you build

Connect to Sales views → link Date/Region → DAX: Sales, Sales LY, Growth % → line chart + bar chart + region slicer.

#### Value you create

The manager stops waiting days for an Excel file. They see it every morning and act faster.

## 6. Your path from here

![Figure 10](assets/01-architecture-flow-and-role-fig10.svg)

*Climb one step at a time. Each step is a hands-on POC in Document 3.*

#### Is this role a good fit for you?

**Yes.** You already know where data comes from (ADF). Focus on **SQL → data modeling → DAX**, because interviews test these the most.

#### Indicative pay in India (check current job sites)

0–2 yrs: ₹3–6 LPA · 2–5 yrs: ₹6–12 LPA  
5–8 yrs: ₹12–20 LPA · Lead: ₹20–35+ LPA

### Practise it all on your own laptop

![Figure 11](assets/01-architecture-flow-and-role-fig11.svg)

*Your free local lab. Step-by-step setup is in Document 3.*

---
*This Markdown file mirrors the PDF of the same name in `pdf/guides/`.*
