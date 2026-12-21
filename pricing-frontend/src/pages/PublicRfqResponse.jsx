import { useEffect, useMemo, useState } from 'react';
import API_BASE_URL from '../api';

const emptyCharge = (description = '') => ({ description, amount: '' });
const sections = [
  ['freight_charges', 'Freight charges', 'Ocean / air freight'],
  ['origin_charges', 'Origin charges', 'Handling, documentation, pickup'],
  ['destination_charges', 'Destination charges', 'Terminal, DO, delivery'],
  ['other_charges', 'Other charges', 'Insurance or other applicable fees'],
];

const readJsonSafely = async (response) => {
  const contentType = response.headers.get('content-type') || '';
  if (!contentType.includes('application/json')) {
    return null;
  }
  return response.json();
};

export default function PublicRfqResponse({ token }) {
  const [context, setContext] = useState(null);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [form, setForm] = useState({
    currency: 'USD', validity_date: '', remarks: '',
    freight_charges: [emptyCharge('Base Freight')], origin_charges: [],
    destination_charges: [], other_charges: [],
  });

  useEffect(() => {
    fetch(`${API_BASE_URL}/public/rfq-response/${encodeURIComponent(token)}/`)
      .then(async (response) => {
        const data = await readJsonSafely(response);
        if (!response.ok) {
          throw new Error(data?.detail || `Unable to open this quotation link (HTTP ${response.status}).`);
        }
        if (!data) {
          throw new Error('Unexpected response from server. Please try again later.');
        }
        setContext(data);
        if (data.quotation) {
          setForm((current) => ({ ...current, ...data.quotation }));
        }
      })
      .catch((err) => setError(err.message));
  }, [token]);

  const total = useMemo(() => sections.reduce((sum, [key]) => sum + (form[key] || []).reduce(
    (inner, item) => inner + (Number(item.amount) || 0), 0
  ), 0), [form]);

  const updateCharge = (key, index, field, value) => setForm((current) => {
    const charges = [...(current[key] || [])];
    charges[index] = { ...charges[index], [field]: value };
    return { ...current, [key]: charges };
  });

  const addCharge = (key) => setForm((current) => ({
    ...current, [key]: [...(current[key] || []), emptyCharge()],
  }));

  const removeCharge = (key, index) => setForm((current) => ({
    ...current, [key]: current[key].filter((_, itemIndex) => itemIndex !== index),
  }));

  const submit = async (event) => {
    event.preventDefault();
    setError('');
    setSaving(true);
    try {
      const response = await fetch(`${API_BASE_URL}/public/rfq-response/${encodeURIComponent(token)}/`, {
        method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(form),
      });
      const data = await readJsonSafely(response);
      if (!response.ok) throw new Error(data?.detail || `Unable to submit quotation (HTTP ${response.status}).`);
      setSaved(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  if (error && !context) return <Page><Notice error={error} /></Page>;
  if (!context) return <Page><p className="text-slate-600">Loading RFQ…</p></Page>;
  const { rfq, agent } = context;
  return <Page>
    <header className="mb-6 border-b border-slate-200 pb-5">
      <p className="text-sm font-semibold text-slate-500">FreightFlow · RFQ response</p>
      <h1 className="mt-1 text-2xl font-bold text-slate-900">Submit your quotation</h1>
      <p className="mt-2 text-sm text-slate-600">Hello {agent.name}. This response is linked only to your organisation.</p>
    </header>
    {error && <Notice error={error} />}
    {saved && <div className="mb-5 rounded-xl bg-emerald-50 p-4 text-sm text-emerald-800">Your quotation has been submitted. You may return to this link to revise it before the response deadline.</div>}
    <section className="mb-6 grid gap-3 rounded-xl bg-slate-50 p-4 text-sm sm:grid-cols-2">
      <div><b>RFQ:</b> {rfq.rfq_no}</div><div><b>Response deadline:</b> {rfq.response_deadline}</div>
      <div><b>Route:</b> {rfq.pol} → {rfq.pod}</div><div><b>Mode:</b> {rfq.shipment_mode}</div>
      <div><b>Commodity:</b> {rfq.commodity || 'Not specified'}</div><div><b>Shipment type:</b> {rfq.shipment_type || 'Not specified'}</div>
      <div><b>Gross weight:</b> {rfq.gross_weight ? `${rfq.gross_weight} ${rfq.gross_weight_unit || 'kg'}` : 'Not specified'}</div><div><b>Volume / Packages:</b> {rfq.volume_cbm ? `${rfq.volume_cbm} CBM` : '—'} / {rfq.no_of_packages ? `${rfq.no_of_packages} pkgs` : '—'}</div>
      {rfq.cargo_description && <div className="sm:col-span-2"><b>Cargo description:</b> {rfq.cargo_description}</div>}
    </section>
    <form onSubmit={submit} className="space-y-6">
      <section className="grid gap-4 sm:grid-cols-2">
        <label className="text-sm font-medium text-slate-700">Currency<select value={form.currency} onChange={(e) => setForm({ ...form, currency: e.target.value })} className="field"><option>USD</option><option>EUR</option><option>INR</option><option>GBP</option><option>AED</option></select></label>
        <label className="text-sm font-medium text-slate-700">Rate validity date<input required type="date" value={form.validity_date || ''} onChange={(e) => setForm({ ...form, validity_date: e.target.value })} className="field" /></label>
      </section>
      {sections.map(([key, title, hint]) => <section key={key} className="rounded-xl border border-slate-200 p-4">
        <h2 className="font-semibold text-slate-900">{title}</h2><p className="mb-3 text-xs text-slate-500">{hint}</p>
        {(form[key] || []).map((charge, index) => <div key={index} className="mb-2 grid grid-cols-[1fr_9rem_auto] gap-2">
          <input required placeholder="Description" value={charge.description} onChange={(e) => updateCharge(key, index, 'description', e.target.value)} className="field mt-0" />
          <input required min="0" step="0.01" type="number" placeholder="Amount" value={charge.amount} onChange={(e) => updateCharge(key, index, 'amount', e.target.value)} className="field mt-0" />
          <button type="button" onClick={() => removeCharge(key, index)} className="px-2 text-sm text-red-700">Remove</button>
        </div>)}
        <button type="button" onClick={() => addCharge(key)} className="text-sm font-semibold text-slate-700 underline">Add charge</button>
      </section>)}
      <section className="rounded-xl bg-slate-900 p-4 text-white"><span className="text-sm">Total buying rate</span><strong className="float-right text-xl">{form.currency} {total.toFixed(2)}</strong></section>
      <label className="block text-sm font-medium text-slate-700">Remarks and terms<textarea value={form.remarks || ''} onChange={(e) => setForm({ ...form, remarks: e.target.value })} className="field" rows="4" placeholder="Transit time, free days, exclusions, and terms" /></label>
      <button disabled={saving} className="w-full rounded-xl bg-slate-800 px-4 py-3 font-semibold text-white disabled:opacity-50">{saving ? 'Submitting…' : saved ? 'Update quotation' : 'Submit quotation'}</button>
    </form>
  </Page>;
}

function Page({ children }) { return <main className="min-h-screen bg-slate-100 p-4 sm:p-8"><div className="mx-auto max-w-3xl rounded-2xl bg-white p-5 shadow-sm sm:p-8">{children}</div></main>; }
function Notice({ error }) { return <div className="rounded-xl bg-red-50 p-4 text-sm text-red-800">{error}</div>; }
