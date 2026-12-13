// UBL-TR 1.2 e-Arşiv fatura XML'i. Görünüm eLogo'nun portaldaki varsayılan tasarımından gelir
// (önceki faturalarla aynı: hizmet satırı + "Genel Açıklamalar" notları + Yalnız ... TL).
import { esc } from './elogo.mjs';

export const SUPPLIER = {
  vkn: '6311925259', name: 'NO YAPIM VE ORGANİZASYON LİMİTED ŞİRKETİ', office: 'BEYOĞLU VERGİ DAİRESİ',
  street: 'Hüseyinağa Mah. İstiklal Cd. Grand Pera No: 56/58 Kat: 3 Daire: 5', district: 'BEYOĞLU', city: 'İSTANBUL', zip: '34425',
  mersis: '0631192525900001', sicil: '1003981', email: 'hello@notiyatro.com', web: 'https://notiyatro.com',
};

const r2 = (n) => Math.round(n * 100) / 100;
const f2 = (n) => r2(n).toFixed(2);

const ONES = ['', 'Bir', 'İki', 'Üç', 'Dört', 'Beş', 'Altı', 'Yedi', 'Sekiz', 'Dokuz'];
const TENS = ['', 'On', 'Yirmi', 'Otuz', 'Kırk', 'Elli', 'Altmış', 'Yetmiş', 'Seksen', 'Doksan'];
function words3(n) { const h = Math.floor(n / 100), t = Math.floor((n % 100) / 10), o = n % 10; return (h ? (h > 1 ? ONES[h] : '') + 'Yüz' : '') + TENS[t] + ONES[o]; }
export function words(n) {
  if (n === 0) return 'Sıfır';
  const groups = [[1e9, 'Milyar'], [1e6, 'Milyon'], [1e3, 'Bin']]; let s = '';
  for (const [v, w] of groups) { const g = Math.floor(n / v); if (g) { s += (v === 1e3 && g === 1 ? '' : words3(g)) + w; n %= v; } }
  return s + words3(n);
}
export function yalniz(total, cur = 'TRY') {
  const lira = Math.floor(total + 1e-9), kurus = Math.round((total - lira) * 100);
  const unit = cur === 'TRY' ? ['TL', 'Kr'] : [cur, 'Cent'];
  return `Yalnız ${words(lira)} ${unit[0]}${kurus ? ' ' + words(kurus) + ' ' + unit[1] : ''}`;
}

const scheme = (id) => (id.length === 11 ? 'TCKN' : 'VKN');
function splitName(full) { const p = full.trim().split(/\s+/); return p.length < 2 ? [p[0] || '-', p[0] || '-'] : [p.slice(0, -1).join(' '), p[p.length - 1]]; }

// d: { uuid, date:'YYYY-MM-DD', time:'HH:MM:SS', buyer:{ id, name, office?, street, district, city, country, countryCode, email, phone },
//      lines:[{ name, total (KDV dahil), vatRate, note? }], notes:[...], currency, pay:{ code:'48'|'42', date, note } }
export function buildEArchive(d) {
  const cur = d.currency || 'TRY';
  const lines = d.lines.map((l, i) => { const net = r2(l.total / (1 + l.vatRate / 100)); return { ...l, i: i + 1, net, vat: r2(l.total - net) }; });
  const net = r2(lines.reduce((s, l) => s + l.net, 0)), vat = r2(lines.reduce((s, l) => s + l.vat, 0)), total = r2(net + vat);
  const rates = {}; lines.forEach((l) => { const x = (rates[l.vatRate] ||= { net: 0, vat: 0 }); x.net = r2(x.net + l.net); x.vat = r2(x.vat + l.vat); });
  const sub = (base, tax, rate) => `<cac:TaxSubtotal><cbc:TaxableAmount currencyID="${cur}">${f2(base)}</cbc:TaxableAmount><cbc:TaxAmount currencyID="${cur}">${f2(tax)}</cbc:TaxAmount><cbc:Percent>${rate}</cbc:Percent><cac:TaxCategory><cac:TaxScheme><cbc:Name>KDV GERCEK</cbc:Name><cbc:TaxTypeCode>0015</cbc:TaxTypeCode></cac:TaxScheme></cac:TaxCategory></cac:TaxSubtotal>`;
  const b = d.buyer, bid = b.id, isP = scheme(bid) === 'TCKN', [fn, ln] = splitName(b.name), S = SUPPLIER;
  const party = (p) => `<cac:Party>${p.web ? `<cbc:WebsiteURI>${esc(p.web)}</cbc:WebsiteURI>` : ''}<cac:PartyIdentification><cbc:ID schemeID="${p.scheme}">${esc(p.id)}</cbc:ID></cac:PartyIdentification>${p.extraIds || ''}${p.person ? '' : `<cac:PartyName><cbc:Name>${esc(p.name)}</cbc:Name></cac:PartyName>`}<cac:PostalAddress><cbc:StreetName>${esc(p.street)}</cbc:StreetName><cbc:CitySubdivisionName>${esc(p.district)}</cbc:CitySubdivisionName><cbc:CityName>${esc(p.city)}</cbc:CityName>${p.zip ? `<cbc:PostalZone>${esc(p.zip)}</cbc:PostalZone>` : ''}<cac:Country><cbc:IdentificationCode>${esc(p.cc || 'TR')}</cbc:IdentificationCode><cbc:Name>${esc(p.country || 'Türkiye')}</cbc:Name></cac:Country></cac:PostalAddress><cac:PartyTaxScheme><cac:TaxScheme><cbc:Name>${esc(p.office || '')}</cbc:Name></cac:TaxScheme></cac:PartyTaxScheme><cac:Contact>${p.phone ? `<cbc:Telephone>${esc(p.phone)}</cbc:Telephone>` : ''}${p.email ? `<cbc:ElectronicMail>${esc(p.email)}</cbc:ElectronicMail>` : ''}</cac:Contact>${p.person ? `<cac:Person><cbc:FirstName>${esc(p.person[0])}</cbc:FirstName><cbc:FamilyName>${esc(p.person[1])}</cbc:FamilyName></cac:Person>` : ''}</cac:Party>`;
  const supplier = party({ ...S, id: S.vkn, scheme: 'VKN', cc: 'TR', extraIds: `<cac:PartyIdentification><cbc:ID schemeID="MERSISNO">${S.mersis}</cbc:ID></cac:PartyIdentification><cac:PartyIdentification><cbc:ID schemeID="TICARETSICILNO">${S.sicil}</cbc:ID></cac:PartyIdentification>` });
  const customer = party({ id: bid, scheme: scheme(bid), name: b.name, person: isP ? [fn, ln] : null, street: b.street, district: b.district || b.city, city: b.city, cc: b.countryCode || 'TR', country: b.country || 'Türkiye', office: isP ? '' : b.office, email: b.email, phone: b.phone });
  const notes = [...(d.notes || []), yalniz(total, cur)].map((n) => `<cbc:Note>${esc(n)}</cbc:Note>`).join('');
  const invLines = lines.map((l) => `<cac:InvoiceLine><cbc:ID>${l.i}</cbc:ID>${l.note ? `<cbc:Note>${esc(l.note)}</cbc:Note>` : ''}<cbc:InvoicedQuantity unitCode="C62">1</cbc:InvoicedQuantity><cbc:LineExtensionAmount currencyID="${cur}">${f2(l.net)}</cbc:LineExtensionAmount><cac:TaxTotal><cbc:TaxAmount currencyID="${cur}">${f2(l.vat)}</cbc:TaxAmount>${sub(l.net, l.vat, l.vatRate)}</cac:TaxTotal><cac:Item><cbc:Description>${esc(l.name)}</cbc:Description><cbc:Name>${esc(l.name)}</cbc:Name><cac:SellersItemIdentification><cbc:ID>Hizmet</cbc:ID></cac:SellersItemIdentification></cac:Item><cac:Price><cbc:PriceAmount currencyID="${cur}">${f2(l.net)}</cbc:PriceAmount></cac:Price></cac:InvoiceLine>`).join('');
  const pay = d.pay ? `<cac:PaymentMeans><cbc:PaymentMeansCode>${d.pay.code}</cbc:PaymentMeansCode>${d.pay.date ? `<cbc:PaymentDueDate>${d.pay.date}</cbc:PaymentDueDate>` : ''}${d.pay.note ? `<cbc:InstructionNote>${esc(d.pay.note)}</cbc:InstructionNote>` : ''}</cac:PaymentMeans>` : '';
  const rate = cur === 'TRY' ? '' : `<cac:PricingExchangeRate><cbc:SourceCurrencyCode>${cur}</cbc:SourceCurrencyCode><cbc:TargetCurrencyCode>TRY</cbc:TargetCurrencyCode><cbc:CalculationRate>${d.fx}</cbc:CalculationRate></cac:PricingExchangeRate>`;
  return `<?xml version="1.0" encoding="UTF-8"?>
<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2" xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2" xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2" xmlns:ext="urn:oasis:names:specification:ubl:schema:xsd:CommonExtensionComponents-2"><ext:UBLExtensions><ext:UBLExtension><ext:ExtensionContent/></ext:UBLExtension></ext:UBLExtensions><cbc:UBLVersionID>2.1</cbc:UBLVersionID><cbc:CustomizationID>TR1.2</cbc:CustomizationID><cbc:ProfileID>EARSIVFATURA</cbc:ProfileID><cbc:ID>${esc(d.no)}</cbc:ID><cbc:CopyIndicator>false</cbc:CopyIndicator><cbc:UUID>${d.uuid}</cbc:UUID><cbc:IssueDate>${d.date}</cbc:IssueDate><cbc:IssueTime>${d.time}</cbc:IssueTime><cbc:InvoiceTypeCode>SATIS</cbc:InvoiceTypeCode>${notes}<cbc:DocumentCurrencyCode>${cur}</cbc:DocumentCurrencyCode><cbc:LineCountNumeric>${lines.length}</cbc:LineCountNumeric><cac:AdditionalDocumentReference><cbc:ID>gonderimSekli</cbc:ID><cbc:IssueDate>${d.date}</cbc:IssueDate><cbc:DocumentType>ELEKTRONIK</cbc:DocumentType></cac:AdditionalDocumentReference>${d.design ? `<cac:AdditionalDocumentReference><cbc:ID>${d.uuid}</cbc:ID><cbc:IssueDate>${d.date}</cbc:IssueDate><cbc:DocumentType>XSLT</cbc:DocumentType><cac:Attachment><cbc:EmbeddedDocumentBinaryObject characterSetCode="UTF-8" encodingCode="Base64" filename="${esc(d.design.filename)}" mimeCode="application/xml">${d.design.b64}</cbc:EmbeddedDocumentBinaryObject></cac:Attachment></cac:AdditionalDocumentReference>` : ''}<cac:AccountingSupplierParty>${supplier}</cac:AccountingSupplierParty><cac:AccountingCustomerParty>${customer}</cac:AccountingCustomerParty>${pay}${rate}<cac:TaxTotal><cbc:TaxAmount currencyID="${cur}">${f2(vat)}</cbc:TaxAmount>${Object.entries(rates).map(([k, v]) => sub(v.net, v.vat, k)).join('')}</cac:TaxTotal><cac:LegalMonetaryTotal><cbc:LineExtensionAmount currencyID="${cur}">${f2(net)}</cbc:LineExtensionAmount><cbc:TaxExclusiveAmount currencyID="${cur}">${f2(net)}</cbc:TaxExclusiveAmount><cbc:TaxInclusiveAmount currencyID="${cur}">${f2(total)}</cbc:TaxInclusiveAmount><cbc:AllowanceTotalAmount currencyID="${cur}">0.00</cbc:AllowanceTotalAmount><cbc:PayableAmount currencyID="${cur}">${f2(total)}</cbc:PayableAmount></cac:LegalMonetaryTotal>${invLines}</Invoice>`;
}
