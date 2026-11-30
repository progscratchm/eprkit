# Guide pages added Nov 30, 2026. Imported by build_site.py, which supplies page().
GUIDES_CHECKED = "November 30, 2026"

GUIDE_LIST = [
    ("guides/may-31-epr-deadline.html", "May 31, 2027: the packaging EPR reporting deadline, state by state"),
    ("guides/epr-penalties-by-state.html", "Packaging EPR penalties by state"),
    ("guides/small-producer-exemptions.html", "Do you owe packaging EPR reports? Small-producer exemptions in every state"),
]

CTA = '<p><a class="btn" href="/book">Book a 15-minute call</a> <a class="btn ghost" href="/#check">Run the free state check</a></p>'


def build(page):
    page("guides/may-31-epr-deadline.html", GUIDE_LIST[0][1],
         "What's due on May 31, 2027 in California, Oregon, Colorado, Washington, Minnesota and Maryland, which report each state takes, and a plan to be ready in time.",
         f"""
<div class="kicker">Guide &middot; Deadlines</div>
<h1>May 31, 2027: the packaging EPR reporting deadline, state by state</h1>
<p class="note">Last checked {GUIDES_CHECKED}.</p>
<p class="lead">If you sold packaged products into California, Oregon, Colorado, Washington, Minnesota or Maryland in 2026, a report on that packaging is expected by May 31, 2027. Every one of these states uses the same producer responsibility organization, Circular Action Alliance (CAA), so it is one deadline in one portal. The amount of work behind it varies a lot by state.</p>

<h2>What's due, by state</h2>
<table>
  <tr><th>State</th><th>Due May 31, 2027</th><th>Level of detail</th></tr>
  <tr><td>California</td><td>Annual supply report and source reduction report, on 2026 data</td><td>Full: weights in 95 categories, plus plastic component weights and counts</td></tr>
  <tr><td>Oregon</td><td>Annual supply report on 2026 data</td><td>Full: pounds in about 60 categories</td></tr>
  <tr><td>Colorado</td><td>Annual supply report on 2026 data</td><td>Full: Colorado's own category list</td></tr>
  <tr><td>Washington</td><td>Simplified supply report on 2026 data</td><td>Simplified: weights in broad material groups</td></tr>
  <tr><td>Minnesota</td><td>Simplified supply report on 2026 data</td><td>Simplified</td></tr>
  <tr><td>Maryland</td><td>Supply report on 2026 data</td><td>Simplified in 2026; CAA hasn't yet confirmed the format for 2027</td></tr>
  <tr><td>Maine</td><td>Nothing yet</td><td>No stewardship organization is under contract, so the program isn't running</td></tr>
</table>
<p>May 31 is CAA's standard date under its reporting policy. No statute sets it, and CAA hadn't posted its 2027 reporting table when we last checked. It could still move, and California's launch-year requirements could change it there. Check the CAA producer portal in the spring.</p>

<h2>Other 2027 dates that come with it</h2>
<ul>
  <li><b>January 2027:</b> CAA invoices the first half of 2027 fees in California, Oregon and Colorado. Washington's first early-fee invoices are expected too. The second half is invoiced in July.</li>
  <li><b>January 1, 2027:</b> California's program is set to launch. From then, a producer that isn't participating can be barred from selling covered packaging in the state.</li>
  <li><b>Minnesota and Maryland:</b> no fee invoices are scheduled for 2027.</li>
</ul>

<h2>What a full report needs</h2>
<p>For California, Oregon and Colorado the report is built from three things: what you sold into each state, what packaging each product ships in, and what each piece of packaging weighs.</p>
<ol>
  <li><b>Sales by state.</b> A full calendar year of 2026 orders with ship-to states, from every channel: Shopify, Amazon, your 3PL, wholesale and retail partners.</li>
  <li><b>A packaging list for every product.</b> Primary packaging (bottle, cap, label, carton) and shipping packaging (mailer, box, void fill, tape, packing slip).</li>
  <li><b>A weight and category for every item.</b> From a kitchen scale, a supplier spec sheet or a reference library. California also wants the weight and count of plastic parts on non-plastic items, like a pump on a glass bottle.</li>
  <li><b>A written methodology</b> explaining your sources and assumptions, which California and Colorado ask for.</li>
</ol>

<h2>A plan that gets you there</h2>
<table>
  <tr><th>When</th><th>What to do</th></tr>
  <tr><td>January</td><td>Export 2026 orders from every channel as soon as the year closes. Confirm which states you owe.</td></tr>
  <tr><td>February</td><td>List packaging for each product, starting with your best sellers.</td></tr>
  <tr><td>March</td><td>Weigh or look up each item and assign categories. Build the state totals.</td></tr>
  <tr><td>April</td><td>Check totals against each portal's rules and enter the data. Get your signer lined up.</td></tr>
  <tr><td>May</td><td>Submit early. California reports lock once submitted, so check before you press the button.</td></tr>
</table>
<p>Starting in April usually works for a small catalog. A brand with 200 SKUs, custom packaging and three sales channels needs the full five months.</p>

<h2>Sources</h2>
<ul>
  <li>EPR Atlas, <a href="https://epratlas.com/epr-reporting-deadlines/">Packaging EPR reporting deadlines by state</a> (updated November 23, 2026)</li>
  <li>Venable, <a href="https://www.venable.com/insights/publications/2026/04/epr-deadlines-are-arriving-what-to-do-before">EPR deadlines are arriving: what to do before May 31</a></li>
  <li>FilingTitan, <a href="https://filingtitan.com/resources/packaging-epr-states-and-deadlines">Packaging EPR deadlines by state: 2027</a></li>
  <li>CAA, <a href="https://circularactionalliance.org/producer-guidance-ca">California producer guidance</a></li>
</ul>
<p>Related: <a href="/guides/california-sb54-supply-report.html">how to file California's report</a>, <a href="/guides/epr-penalties-by-state.html">penalties by state</a>, <a href="/guides/small-producer-exemptions.html">small-producer exemptions</a>.</p>
{CTA}
""")

    page("guides/epr-penalties-by-state.html", GUIDE_LIST[1][1],
         "Maximum fines for missing packaging EPR obligations in California, Oregon, Colorado, Washington, Minnesota and Maryland, plus notice periods and sales bans.",
         f"""
<div class="kicker">Guide &middot; Enforcement</div>
<h1>Packaging EPR penalties by state</h1>
<p class="note">Last checked {GUIDES_CHECKED}. These are statutory maximums, not amounts any state has charged.</p>
<p class="lead">For most brands with $5 million to $50 million in revenue, packaging EPR fees run to hundreds or a few thousand dollars a year. Penalties for not participating are counted per day. That gap is why the reporting deadline matters more than the fee.</p>

<h2>Maximum penalties</h2>
<table>
  <tr><th>State</th><th>Maximum penalty</th><th>Before it applies</th></tr>
  <tr><td>California</td><td>Up to $50,000 per day per violation; $25,000 for producers that meet the small-producer criteria</td><td>Accrues from 30 days after a notice of violation. An approved corrective action plan avoids the penalty.</td></tr>
  <tr><td>Oregon</td><td>Up to $25,000 per day</td><td>Notice from CAA, then a correction window from the state before a producer is named publicly</td></tr>
  <tr><td>Colorado</td><td>First violation $5,000, plus $1,500 per continuing day. Rises to $10,000 plus $3,000 a day, then $20,000 plus $6,000 a day for repeats</td><td>Penalties can be waived for problems found in a self-audit and voluntarily disclosed</td></tr>
  <tr><td>Minnesota</td><td>Up to $25,000 per day. Repeat violations can reach $50,000 and $100,000 per day once the stewardship plan is approved</td><td>The higher tiers depend on plan approval, expected in late 2028</td></tr>
  <tr><td>Maryland</td><td>$5,000 for a first violation, $10,000 for a second, $20,000 for later ones; each day after the correction period is a separate violation</td><td>Written notice, then 60 days to correct</td></tr>
  <tr><td>Washington</td><td>Up to $1,000 per violation per day, $10,000 for a second or later violation</td><td>Written notice, then 60 days to correct</td></tr>
  <tr><td>Maine</td><td>No penalties in practice yet</td><td>The program has no stewardship organization under contract</td></tr>
</table>

<h2>Sales bans can cost more than fines</h2>
<p>Several states bar producers that aren't participating from selling covered products there at all.</p>
<ul>
  <li><b>Colorado:</b> in effect since July 1, 2025.</li>
  <li><b>California:</b> from January 1, 2027.</li>
  <li><b>Maryland:</b> from October 29, 2028, or a later date the state sets.</li>
  <li><b>Washington:</b> for producers that aren't CAA members, from March 2029.</li>
</ul>

<h2>Being named publicly</h2>
<p>Oregon publishes producer status reports, and producers that haven't registered can be listed. California can also list producers as noncompliant. Each of these lists is public, so customers and competitors can see it.</p>

<h2>What this means in practice</h2>
<ul class="check">
  <li>Penalties start after a notice in most states, so a missed step can usually be fixed before fines build up. The fix is to register, report, and keep records of how you built the numbers.</li>
  <li>Report on time, even if some numbers are estimates. Write down how you made each estimate so you can correct it later.</li>
  <li>If you think you are exempt, keep the evidence: your revenue for the year and your tonnage estimate for each state. In California, apply for the exemption; it isn't automatic.</li>
</ul>

<h2>Sources</h2>
<ul>
  <li>FilingTitan, <a href="https://filingtitan.com/resources/epr-penalties-by-state">EPR packaging penalties by state</a>, citing Cal. Pub. Res. Code &sect;42081, C.R.S. 25-17-710, Minn. Stat. 115A.1462, Md. Env. &sect;9-2512(b) and RCW 70A.208.230</li>
  <li>EPR Atlas, <a href="https://epratlas.com/epr-laws-by-state/">US packaging EPR laws by state</a></li>
  <li>Mayer Brown, <a href="https://www.mayerbrown.com/en/insights/publications/2026/02/epr-packaging-laws-moving-from-concept-to-compliance">EPR packaging laws moving from concept to compliance</a></li>
  <li>Baker Donelson, <a href="https://www.bakerdonelson.com/countdown-to-compliance-packaging-epr-deadlines">Countdown to compliance: packaging EPR deadlines</a></li>
</ul>
<p class="note">Not legal advice. For a specific notice or penalty, talk to a lawyer.</p>
<p>Related: <a href="/guides/may-31-epr-deadline.html">what's due May 31, 2027</a>, <a href="/guides/small-producer-exemptions.html">small-producer exemptions</a>.</p>
{CTA}
""")

    page("guides/small-producer-exemptions.html", GUIDE_LIST[2][1],
         "The small-producer exemption tests for packaging EPR in California, Oregon, Colorado, Washington, Minnesota, Maryland and Maine: revenue, tonnage, and when you must apply.",
         f"""
<div class="kicker">Guide &middot; Exemptions</div>
<h1>Do you owe packaging EPR reports? Small-producer exemptions in every state</h1>
<p class="note">Last checked {GUIDES_CHECKED}.</p>
<p class="lead">Every packaging EPR state exempts small producers, and every state draws the line differently. A brand can be exempt in Oregon and obligated in Minnesota in the same year. Here are the tests, state by state.</p>

<h2>The tests</h2>
<table>
  <tr><th>State</th><th>Exempt if</th><th>Automatic?</th></tr>
  <tr><td>California</td><td>Under $1 million in gross sales in California. There is no tonnage test.</td><td>No. You apply to CalRecycle; an approved exemption lasts two years.</td></tr>
  <tr><td>Oregon</td><td>Under $5 million in global gross revenue, <b>or</b> under 1 metric ton (2,205 lbs) of packaging into Oregon</td><td>Yes. Related companies are added together first.</td></tr>
  <tr><td>Colorado</td><td>Under $5,779,297 in global gross revenue (adjusted for inflation each July 1), <b>or</b> under 1 ton into Colorado</td><td>Yes</td></tr>
  <tr><td>Washington</td><td>Under $5 million in global gross revenue, <b>or</b> under 1 ton into Washington. Agricultural producers have a third test.</td><td>Yes</td></tr>
  <tr><td>Minnesota</td><td>Under $2 million in global gross revenue, <b>or</b> under 1 ton into Minnesota</td><td>Yes</td></tr>
  <tr><td>Maryland</td><td>Under $2 million in global gross revenue, <b>or</b> under 1 ton into Maryland</td><td>The state publishes an exemption determination request form</td></tr>
  <tr><td>Maine</td><td>Under $2 million in gross revenue ($5 million for a transition period), <b>or</b> under 1 ton into Maine</td><td>The program isn't running yet</td></tr>
</table>
<p>In every state except California, meeting either test is enough. Only Oregon says metric ton; the other states say "one ton" without defining it, so working to 2,000 lbs is the cautious reading.</p>

<h2>Three details that catch growing brands</h2>
<h3>Revenue is global, not in-state</h3>
<p>Outside California, the revenue test counts all your revenue, everywhere, from every channel. A $6 million brand that sells only a little into Minnesota is over Minnesota's $2 million line.</p>
<h3>California works the other way</h3>
<p>California looks only at your California sales, and you must apply. If you sell $800,000 into California and never apply, you are treated as obligated. A brand doing $9 million nationally usually sells more than $1 million into California, since about 12% of Americans live there.</p>
<h3>Oregon adds related companies together</h3>
<p>Oregon combines the revenue and tonnage of associated producers, such as a parent and its subsidiaries, before applying the tests. Two sister brands can each be exempt on their own and obligated together.</p>

<h2>Estimating your tonnage</h2>
<p>The tonnage test usually decides it for brands between $2 million and $5 million. Multiply your orders into each state by the packaging weight per order, including the product's own packaging and the shipping box. As a rough guide, a state's share of the US population is a fair estimate of its share of your orders:</p>
<table>
  <tr><th>State</th><th>Share of US orders</th><th>US orders a year that put 0.6 lbs-per-order packaging over 1 ton</th></tr>
  <tr><td>California</td><td>11.6%</td><td>No tonnage test</td></tr>
  <tr><td>Washington</td><td>2.3%</td><td>about 143,000</td></tr>
  <tr><td>Maryland</td><td>1.8%</td><td>about 180,000</td></tr>
  <tr><td>Colorado</td><td>1.8%</td><td>about 190,000</td></tr>
  <tr><td>Minnesota</td><td>1.7%</td><td>about 195,000</td></tr>
  <tr><td>Oregon</td><td>1.3%</td><td>about 290,000 (metric ton)</td></tr>
</table>
<p>Heavier packaging moves the line down fast: glass jars, rigid gift boxes and subscription boxes can put a brand over 1 ton with a third of these orders. Use your own order data where you have it; the <a href="/#check">free state check</a> does this math for all states at once.</p>

<h2>If you are exempt</h2>
<ul class="check">
  <li>Keep the evidence for each year: revenue, and your tonnage estimate per state with how you got it.</li>
  <li>Apply in California before you rely on it.</li>
  <li>Check again every year. Revenue grows, Colorado's line moves each July, and Maine's threshold will drop from $5 million to $2 million.</li>
</ul>

<h2>Sources</h2>
<ul>
  <li>EPR Atlas, <a href="https://epratlas.com/epr-de-minimis/">EPR de minimis thresholds by state</a>, citing PRC 42060(a)(5), ORS 459A.863, C.R.S. 25-17-713, RCW 70A.208.020(16), Minn. Stat. 115A.1441, COMAR 26.04.14 and 38 MRSA 2146</li>
  <li>CDPHE, <a href="https://cdphe.colorado.gov/hm/epr-program">Colorado Producer Responsibility program</a></li>
  <li>EcoEnclose, <a href="https://ecoenclose.com/resources/epr-packaging-requirements">EPR packaging requirements</a></li>
  <li>US Census Bureau, 2025 state population estimates (order shares)</li>
</ul>
<p class="note">Not legal advice. If you are close to a line, check the statute or ask the state agency.</p>
<p>Related: <a href="/guides/oregon-epr-exemptions.html">Oregon exemptions in detail</a>, <a href="/guides/may-31-epr-deadline.html">what's due May 31, 2027</a>, <a href="/guides/epr-penalties-by-state.html">penalties by state</a>.</p>
{CTA}
""")
