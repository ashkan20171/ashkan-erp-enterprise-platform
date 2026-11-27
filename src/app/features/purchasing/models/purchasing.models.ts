export type PurchaseRequestStatus = 'pending' | 'approved' | 'rejected';
export type PurchaseOrderStatus = 'draft' | 'approved' | 'ordered' | 'partially-received' | 'received' | 'closed';
export type InvoiceStatus = 'issued' | 'partially-paid' | 'paid' | 'overdue';

export interface Supplier { id: string; name: string; category: string; phone: string; city: string; rating: number; active: boolean; }
export interface PurchaseRequest { id: string; requester: string; department: string; items: number; total: number; priority: 'high'|'normal'|'low'; status: PurchaseRequestStatus; date: string; }
export interface PurchaseOrder { id: string; supplier: string; items: number; total: number; status: PurchaseOrderStatus; expectedDate: string; }
export interface PurchaseInvoice { id: string; supplier: string; total: number; paid: number; dueDate: string; status: InvoiceStatus; }
export interface PurchasePayment { id: string; supplier: string; amount: number; method: string; date: string; reference: string; }
