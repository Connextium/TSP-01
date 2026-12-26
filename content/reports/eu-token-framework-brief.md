# 1. Token framework and parties

**Token purpose, rights, movement and permissions.** This brief condenses the EU Reference's second edition. It retains the research cut-off of **25 December 2026** and uses fictional numerical cases. The analysis concerns EU law interacting with Member State property, contract and insolvency rules; the UK and Switzerland have separate regimes.

Tokenisation changes how an instrument is recorded and controlled. The holder's enforceable rights and the actual activities determine its legal and regulatory treatment. A payment function can coexist with an issuer claim, and a debt claim need not have a prefunded reserve. [R01] [R03] [R10] [R16]

## Four questions, plus two cross-checks

| Dimension | What to establish |
| --- | --- |
| Economic purpose | Payment, investment, business funding, access or evidence of ownership. Uses can overlap. |
| Holder rights | The proprietary, contractual or statutory right; each debtor; performance trigger; governing law; priority and recourse. |
| Movement | Issuance, gift, payment, custody move, sale, swap, redemption or maturity. Identify every relevant leg. |
| Permissions | Each legal entity's actual services, authorisation or exemption, client mandate and counterparty eligibility. |

**Backing:** identify the assets, their legal owner, segregation, liquidity and availability. **Records:** identify the token ledger, recognised holder register, liability records and underlying asset or bank records. These establish different facts. [R47]

## Roles are functions, not interchangeable labels

| Role | Responsibility and boundary |
| --- | --- |
| Asset owner | Holds legal title to the underlying property. An SPV or fund may own it rather than token holders. |
| Issuer | Creates the legal instrument and bears its issuance obligations. Deploying a smart contract alone does not make a contractor its issuer. |
| Obligor | Owes repayment, redemption or delivery. An SPV's note debt and an operating borrower's loan debt are separate relationships. |
| Custodian | Safeguards assets or controls access for another party. Token custody differs from custody of backing and does not itself make the provider the debtor. |
| Distributor / intermediary | Markets, places, routes, executes, transfers or exchanges instruments. Each actual function requires its own assessment. |

**Custody is optional for the holder's token access.** Self-custody and an appointed token custodian are alternative operating arrangements across the lifecycle. This does not remove legally required safeguarding or reserve custody. [R15] [R22]

**Backing varies.** An allocated property interest, a fund portfolio, pledged collateral, a segregated reserve and an unsecured borrower's future cash flows create different exposures. Holding a fund unit or note does not automatically confer title to each underlying asset. [R03] [R14] [R42]

<!-- PAGE -->

# 2. Lifecycle, payment and records

A token transfer describes movement. A payment describes the obligation intended to be discharged. An exchange is a purchase, sale or swap with consideration in funds or another asset. A payment can transfer an existing token without another token being returned. The contract and applicable law determine discharge. [R02] [R27] [R31] [R32]

## Four events with different counterparties

| Event | Actors and economic flow | What establishes completion |
| --- | --- | --- |
| Issue / allocate | Subscriber supplies funds or property; issuer creates or allocates the defined interest. | Valid terms, confirmed receipt, eligible holder, allocation and backing reconciliation. |
| Transfer / pay | Existing holder transfers an interest to another holder, directly or through a service provider. | Recognised entitlement change; valid authority and any agreed invoice discharge. |
| Sale / exchange | Buyer supplies consideration to the seller or execution chain; the instrument moves to the buyer. | Both legs, agreed price, valid transfer and settlement evidence. The issuer need not receive the price. |
| Redeem / mature / deliver | Issuer or other obligor performs against the holder's right, if such a right exists. | Lawful payout or delivery, settled liability, register update and appropriate token retirement. |

These events are not a mandatory sequence. Tokens may circulate through many transfers or trades, and some ownership interests have no redemption right. A paying agent routes funds without automatically replacing the debtor.

## Four records can change independently

| Record | Ordinary holder-to-holder transfer |
| --- | --- |
| Token balances | The parties' addresses or accounts change; an internal custody reassignment may leave an omnibus address unchanged. |
| Legal entitlement | The recognised holder changes if the applicable transfer mechanics are satisfied. |
| Issuer / obligor liability | The aggregate obligation can remain unchanged. |
| Backing assets | No associated reserve or underlying-property movement is intrinsically required. |

## A burn is not proof of payout

Assume 10,000 EMT units with EUR1 redemption value and EUR10,000 cash backing. Fees, valuation changes and unrelated activity are omitted.

| Snapshot | Units | Token claims | Pending payout | Total owed | Cash backing |
| --- | --- | --- | --- | --- | --- |
| Funded issue | 10,000 | EUR10,000 | EUR0 | EUR10,000 | EUR10,000 |
| Payment, then trade | 10,000 | EUR10,000 | EUR0 | EUR10,000 | EUR10,000 |
| 2,000 burned first | 8,000 | EUR8,000 | EUR2,000 | EUR10,000 | EUR10,000 |
| Payout confirmed | 8,000 | EUR8,000 | EUR0 | EUR8,000 | EUR8,000 |

Burning first leaves the redeemer's unpaid claim until payout. This illustrative sequence is not a required order or an IFRS journal model. Reserve management can occur without holder transfers; interbank deposit transfers can require settlement. [R08] [R10] [R14]

<!-- PAGE -->

# 3. EU permissions: instrument and activity

Classify the instrument from its rights and applicable exclusions, then identify each provider's actual service. A securities token can sit outside MiCA while the EMT used to purchase it follows a separate MiCA/payment-services path. RWA is an economic description rather than one EU licence category. [R01] [R03]

## Instrument map

| Instrument | Starting regulatory path and holder relationship |
| --- | --- |
| Share, bond or fund unit | Financial-instrument analysis, relevant corporate/fund and offer rules, and service-specific securities permissions. Tokenisation does not remove them. [R03] [R04] [R07] [R42] |
| Genuine bank deposit | Banking/deposit framework. A DLT record need not change the deposit claim into an EMT. [R08] |
| EMT | One-official-currency reference within MiCA. Generally a credit-institution or EMI issuer route; white-paper, received-funds and redemption requirements. Holders have an issuer claim; redemption is at par in non-e-money funds under Article 49. [R09] [R10] [R11] |
| ART | Other qualifying stable-value reference, after exclusions. Assess the issuer route, reserve, eligible custody and Article 39 redemption in market-value non-e-money funds or referenced assets. [R13] [R14] [R15] [R16] |
| Other in-scope crypto-asset | Title II offer/white-paper duties and exceptions, plus the actual crypto-asset services. A notified white paper is not a universal issuer licence. [R48] |

## Activity map

| Actual service | MiCA route to examine | Financial-instrument / payment interaction |
| --- | --- | --- |
| Client token custody | Custody and administration; agreement, positions, segregation and return. Article 75. | Securities custody, bank/CSD and national rules depend on the arrangement. |
| Client transfer | Transfer service and mandate. Article 82. | EMT transfers can also be payment services; assess PSD2 and Article 70(4). |
| Principal dealing | Exchange using the firm's own capital. Article 77. | MiFID dealing-on-own-account analysis where the instrument is a security. |
| Agency / routing | Execution or reception/transmission. Articles 78 and 80. | MiFID execution or order-routing permissions as applicable. |
| Placement | Placing on behalf of an offeror. Article 79. | Securities placement/underwriting and offer rules as relevant. |
| Multilateral venue | Trading-platform operation. Article 76. | Regulated-market, MTF/OTF or specific DLT-infrastructure analysis. |

MiCA authorisation is service-specific; existing financial entities have defined notification/equivalence routes. MiFID authorisation is not granted solely for ancillary services. An own-account holder transfer and a professional client-transfer business are different operating facts. [R05] [R06] [R19] [R20] [R21] [R22] [R23] [R24] [R25] [R26] [R27] [R49]

**Permissions distinguish** regulatory authority, offer rules, eligibility, mandates and technical access. An allowlist is not a licence. Outsourcing preserves the firm's responsibility. [R28]

<!-- PAGE -->

# 4. EMT example: supplier payment

**Fictional assumptions.** An eligible EMI, Issuer E, issues a euro EMT called EUR-P. Treasury A acquires 10,000 units against EUR10,000 funding. Supplier B accepts 2,000 units for an invoice. B later sells them to Holder C, who requests issuer redemption. Fees and unrelated activity are omitted.

## Parties, rights and backing

| Party | Relationship |
| --- | --- |
| Issuer E | Creates EUR-P and is its redemption obligor. A bank or outsourced agent does not replace E's holder obligation. |
| Treasury A / Supplier B | A owes B the commercial invoice. Acceptance of the EMT payment can discharge that debt on the agreed terms. |
| Holder C | Acquires the existing EMT issuer claim in the later trade and subsequently requests redemption. |
| Bank / token custodian | The bank holds relevant funds under the documented arrangements. Token custody is self-managed or separately appointed. |

## Issuance, payment, exchange and redemption

| Stage | Actors and flow | Result |
| --- | --- | --- |
| 01 Issue | A supplies EUR10,000 bank funding to E's designated arrangements; E allocates 10,000 EUR-P. | The simplified supply, issuer obligation and cash backing become 10,000. |
| 02 Pay | A transfers 2,000 existing EUR-P to B for the invoice. | A holds 8,000; B holds 2,000. No token swap is required. Aggregate issuer liability and backing remain 10,000. |
| 03 Exchange | B sells those 2,000 units to C for EUR2,000 bank funds. | B receives C's price. C becomes the EMT holder; E has not redeemed the units. |
| 04 Redeem | C requests redemption; E arranges EUR2,000 bank payout and reconciles the units and rights. | After confirmed payout, remaining supply, liability and cash backing are 8,000. |

**Two debts, different debtors.** The invoice is A's commercial obligation to B. The EMT is an issuer relationship with E. A payment connects those relationships without making A and E the same obligor. The later trade is a new event with a new counterparty.

**No intrinsic reserve transfer at payment.** E's reserve can stay in place when A pays B and when B sells to C. Reserve use occurs in the illustrated redemption. If the system burns first, preserve C's EUR2,000 pending claim until the payout completes.

## EU activity implications

The issuer route, safeguarding and par-redemption rules follow Articles 48, 49 and 54 and the relevant EMD framework. The all-cash arithmetic simplifies actual safeguarding/investment conditions. [R09] [R10] [R11] [R12]

Professional custody, client transfers and EMT payment services require separate assessment. Principal exchange, agency execution and venue operation differ. EBA advice distinguishes payment-like and specified trading-related services; it establishes neither blanket dual authorisation nor blanket exemption. [R21] [R22] [R23] [R24] [R27] [R32] [R33] [R49]

<!-- PAGE -->

# 5. Debt example: manufacturer note

**Fictional assumptions.** Manufacturer M issues 1,000 transferable NOTE units, each with EUR100 principal and 6% simple interest after one year. The terms give the recognised maturity holder the due payment. The example uses euro funds; any proposed EMT settlement needs separately documented denomination, conversion and discharge terms.

## Who owns assets and who owes the claim?

M owns its business assets and is both issuer and payment obligor. Investors own debt claims, not equity or automatic title to factory equipment. The borrowing is unsecured: no dedicated cash reserve, guarantee or collateral package is assumed. Repayment depends on M's balance sheet and ability to obtain funds.

| Stage | Actors and flow | Legal / economic effect |
| --- | --- | --- |
| 01 Issue | Investor A supplies EUR100,000 consideration; M issues 1,000 NOTE. | M receives business funding and owes the notes under their terms. |
| 02 Transfer | A gives B 100 NOTE through the recognised transfer/register mechanism; no price leg is assumed. | A holds 900; B holds 100. M's total principal debt remains EUR100,000. |
| 03 Exchange | B sells 100 NOTE to C for an assumed EUR9,900. | C acquires the maturity rights; B receives the sale price. This is not repayment by M. |
| 04 Maturity | M funds the payment process; C receives principal and interest for its 100 units. | Those claims can be retired after effective performance and reconciliation. Other holders' payments are separate. |

## Numerical check

| Item for C's 100 notes | Amount |
| --- | --- |
| Principal: 100 x EUR100 | EUR10,000 |
| Interest: EUR10,000 x 6% x 1 year | EUR600 |
| Total contractual maturity payment | EUR10,600 |
| Assumed secondary purchase price | EUR9,900 |

The purchase price and maturity entitlement describe different transactions. The figures are contractual illustrations, not a forecast or credit assessment. C receives the full assumed maturity amount because that is how the example defines the holder's rights; another instrument can have different record dates or accrued-interest terms.

## Custody, backing and permissions

A token custodian may safeguard access or maintain client positions. It does not thereby fund or guarantee M. A creditor transfer does not move the factory. Adding security would require separate analysis of the collateral owner, security provider, perfection, ranking and enforcement.

These transferable notes require securities, offer and professional-service analysis. An EMT used for consideration or lawful contractual payment has a separate issuer relationship and transfer/payment assessment. [R01] [R03] [R04] [R05] [R06] [R07]

<!-- PAGE -->

# 6. RWA example: allocated gold interest

**Fictional assumptions.** GoldCo initially owns 100 grams of allocated vaulted gold. Assume an effective sale and registration arrangement under which each GOLD unit conveys a one-gram co-ownership interest and a delivery right. Investor A acquires 100 units for EUR10,000. The example is conditional on valid property and transfer mechanics under the governing law.

## Four events, one pool of identified gold

| Stage | Actors and flow | Property / instrument consequence |
| --- | --- | --- |
| 01 Issue and sale | A pays GoldCo EUR10,000; GoldCo transfers 100 recognised interests to A. | The price compensates the seller; it is not a second gold reserve. A's assumed interest covers 100 grams. |
| 02 Transfer | A gives B 20 GOLD through the valid transfer mechanism. | A holds 80 and B holds 20. The same 100 grams remain in the vault. |
| 03 Secondary sale | B sells 20 GOLD to C for an assumed EUR2,100. | B receives the price and C acquires the interest. The sale need not move any gold. |
| 04 Delivery | C exercises the assumed delivery right; the authorised process delivers 20 grams and settles the corresponding units. | Vaulted gold and outstanding units fall to 80 after completed delivery and reconciliation. |

## Ownership, custody and performance

| Relationship | Boundary |
| --- | --- |
| Holder and property | The proprietary interest depends on effective legal allocation and transfer, not the one-gram token denomination alone. |
| Holder and vault | Safekeeping, release instructions and the delivery entitlement require a documented arrangement. |
| Holder and token custodian | Controlling access credentials does not automatically give the custodian ownership of the gold. |
| Delivery and token retirement | Returning or burning units alone does not prove receipt of gold or discharge of the delivery entitlement. |

## Similar marketing can describe different rights

A direct co-owner can have a proprietary interest alongside contractual custody and delivery rights. A shareholder or fund-unit holder generally has rights through the entity or fund structure and need not own every gold bar directly. An ART has an issuer-related redemption relationship and reserve protections under its applicable MiCA framework. These arrangements can create different insolvency, valuation and enforcement outcomes. [R03] [R14] [R16] [R42]

Physical backing does not decide the EU branch. Financial-instrument and other exclusions must be considered first; a qualifying value-reference arrangement can instead require ART analysis. The actual documents, rights and stabilisation design matter. This example does not establish that all allocated-gold tokens fall outside MiCA. [R01] [R02] [R03] [R13] [R16]

The investor's purchase price, legal property transfer, vault safekeeping, token access and eventual delivery are separate flows and relationships. The lifecycle connects them without assuming that every token movement relocates the backing.

<!-- PAGE -->

# 7. SPV debt: two obligation chains

**Fictional assumptions.** Finance SPV issues 1,000 SPV-NOTE at EUR1,000, owing one-year principal plus 6% interest. It on-lends EUR1 million to OperatingCo at 7%. Both contracts use bank EUR. The loan is unsecured; note recourse is limited by the assumed terms. No investor assignment, guarantee or equipment lien is assumed.

{{SPV_DIAGRAM}}

| Party | Assets and legal claims |
| --- | --- |
| Noteholders | Own note claims against Finance SPV under Contract N, not automatic ownership of the loan or OperatingCo's equipment. |
| Finance SPV | Owns the loan receivable and collection cash; it is the note issuer and the obligor under its own notes. |
| OperatingCo | Owns its equipment and operating business; it owes a separate loan to the SPV under Contract L. |

**Issue and circulation.** A subscribes EUR1 million; the SPV issues 1,000 notes and on-lends the funds. A gives B 100 notes, then B sells them to C for EUR99,000. A now holds 900 and C holds 100. Neither transfer repays OperatingCo's loan or changes the SPV's aggregate note principal.

## Full performance and shortfall

| Cash priority / result | Full performance | Borrower shortfall |
| --- | --- | --- |
| Borrower funds received by SPV | EUR1,070,000 | EUR800,000 recovery |
| Assumed priority costs | EUR5,000 | EUR5,000 |
| Cash after costs | EUR1,065,000 | EUR795,000 |
| Note claims: principal + interest | EUR1,060,000 | EUR1,060,000 |
| Noteholder payout / shortfall | EUR1,060,000 paid | EUR265,000 shortfall |
| Shareholder residual | EUR5,000 | EUR0 |

Under full performance, A receives EUR954,000 and C receives EUR106,000. A paying agent can route SPV-funded amounts without becoming the note debtor. Borrower repayment and note repayment are separate discharges; the difference funds costs and residual value.

The receivable supports the notes economically without becoming a prefunded cash reserve. Limited recourse does not itself create security or a direct holder claim against OperatingCo. Enforcement, recovery allocation and final extinguishment depend on the contracts and mandatory law. SPV status is not an activity licence; securities, offering and other lending/fund/securitisation rules depend on the structure. [R01] [R03] [R05] [R06] [R07] [R50]

<!-- PAGE -->

# 8. Evidence, regulatory clock and sources

## Connect each event to authority and performance

| Event | Evidence that answers different questions |
| --- | --- |
| Issue | Instrument terms and issuer/obligor identity; offer basis; confirmed subscription or title receipt; allocation; recognised holder; backing reconciliation. |
| Transfer / pay | Client or corporate authority; eligibility; address/account change; legally recognised holder update; agreed commercial discharge where relevant. |
| Trade | Actual counterparty and service role; agreed price; both settlement legs; valid title/entitlement change; failed-leg treatment. |
| Redeem / mature | Entitlement and valuation; lawful performance route; pending-payout record; confirmed funds or delivery; settled liability and retirement. |

Reconcile token balances, holder entitlements, liabilities and backing. A transaction hash establishes a ledger event; final payment, recognised title transfer and legal discharge require their own evidence. A professional licence does not replace a client mandate, and a mandate does not grant a regulatory permission.

## Position retained from the full report's cut-off

| Topic | Position at 25 December 2026 |
| --- | --- |
| MiCA application | Issuer provisions applied from 30 June 2024; general application from 30 December 2024. The maximum CASP continuation period ended 1 July 2026, or earlier on authorisation/refusal. [R29] [R30] |
| EMT / PSD2 overlap | EBA's general no-action transition ended 2 March 2026. Later supervisory treatment is conditional, rather than a universal extension. [R32] [R33] |
| Payment reform | The full report records December 2026 PSD3/PSR signing events. Final L-series publication and exact commencement dates were not verified at its cut-off; signing alone does not establish immediate general application. [R34] [R35] [R36] |
| Operating duties | TFR transfer information, AML/sanctions, DORA and GDPR obligations depend on the actual entities and activities. Pure P2P without a CASP differs from CASP/self-hosted-address transfers. [R37] [R39] [R40] |
| AML Regulation | General application is 10 July 2027, subject to specified exceptions. Existing 2026 AML duties still apply through the relevant framework. [R38] |

## Sources and scope

Reference IDs retain the full report's numbering and link to the underlying primary sources. The full EU Reference contains the 50-entry register, provisions, legal-status notes and detailed qualifications. Binding law, supervisory guidance, legislative progress and participant disclosures are distinct evidence types.

**Core source groups:** MiCA scope and definitions [R01] [R02]; securities qualification and permissions [R03] [R04] [R05] [R06]; EMT issuance/redemption and received funds [R09] [R10] [R11]; ART reserve, custody and redemption [R14] [R15] [R16]; client services and payment interaction [R19] [R21] [R22] [R27] [R31] [R32] [R33].

{{FULL_REFERENCE}}

This brief retains the original assessment's cut-off. National transfer rules, exemptions, current permissions and insolvency priorities remain fact-dependent. The fictional cases establish neither investment performance nor repayment certainty.

<!-- PAGE -->

# Appendix A. Abbreviations

Abbreviations are listed alphabetically. Terms joined by a slash in the report are expanded separately.

| Abbreviation | Full name |
| --- | --- |
| AML | Anti-money laundering |
| ART | Asset-referenced token |
| CASP | Crypto-asset service provider |
| CSD | Central securities depository |
| DLT | Distributed ledger technology |
| DORA | Digital Operational Resilience Act |
| EBA | European Banking Authority |
| EMI | Electronic money institution |
| EMT | Electronic money token (also called an e-money token) |
| GDPR | General Data Protection Regulation |
| IFRS | International Financial Reporting Standards |
| MiCA | Markets in Crypto-assets Regulation |
| MTF | Multilateral trading facility |
| OTF | Organised trading facility |
| PSD2 | Second Payment Services Directive |
| PSD3 | Third Payment Services Directive |
| PSR | Payment Services Regulation |
| RWA | Real-world asset |
| SPV | Special purpose vehicle |
| TFR | Transfer of Funds Regulation |

**Usage in this report.** RWA refers to a real-world asset in the tokenisation context. PSD3 is the short name for the directive on payment services and electronic money services. The abbreviations identify instruments, entities, technologies or regulatory frameworks; they do not establish a provider's authorisation or a legal instrument's application date.

## Terminology references

The original source register covers MiCA definitions [R02], securities terms [R04], electronic money institutions [R12], payment services [R31] [R34] [R35], transfer information [R37], operational resilience [R39] and data protection [R40].

{{ABBREVIATION_SOURCES}}
