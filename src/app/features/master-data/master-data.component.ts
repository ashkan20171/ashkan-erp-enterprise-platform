import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MasterDataService, Customer, Product } from './master-data.service';
import { PermissionService } from '../../core/services/permission.service';
@Component({selector:'ash-master-data',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./master-data.component.html',styleUrls:['./master-data.component.scss']})
export class MasterDataComponent {
  private readonly api=inject(MasterDataService); readonly permissions=inject(PermissionService);
  tab:'customers'|'products'='customers'; query=''; loading=false; error=''; success='';
  customers:Customer[]=[]; products:Product[]=[]; modal:''|'customer'|'product'=''; editId:number|undefined;
  customer:Omit<Customer,'id'>={code:'',name:'',email:'',phone:'',status:'active',credit_limit:0};
  product:Omit<Product,'id'>={sku:'',name:'',category:'عمومی',unit:'عدد',price:0,stock:0,min_stock:0,active:true};
  ngOnInit(){this.load();}
  canEdit(){return this.permissions.can('master-data.edit') || this.permissions.isAdmin();}
  canCreate(){return this.permissions.can('master-data.create') || this.permissions.isAdmin();}
  canDelete(){return this.permissions.can('master-data.delete') || this.permissions.isAdmin();}
  load(){
    this.loading=true; this.error='';
    if(this.tab==='customers'){
      this.api.customers(this.query).subscribe({
        next:data=>{this.customers=data;this.loading=false},
        error:()=>{this.loading=false;this.error='ارتباط با Backend برقرار نشد. ابتدا FastAPI را اجرا کنید.'}
      });
    } else {
      this.api.products(this.query).subscribe({
        next:data=>{this.products=data;this.loading=false},
        error:()=>{this.loading=false;this.error='ارتباط با Backend برقرار نشد. ابتدا FastAPI را اجرا کنید.'}
      });
    }
  }
  setTab(tab:'customers'|'products'){this.tab=tab;this.query='';this.load();}
  openCreate(){if(!this.canCreate())return;this.editId=undefined;this.customer={code:'',name:'',email:'',phone:'',status:'active',credit_limit:0};this.product={sku:'',name:'',category:'عمومی',unit:'عدد',price:0,stock:0,min_stock:0,active:true};this.modal=this.tab==='customers'?'customer':'product';}
  edit(item:Customer|Product){if(!this.canEdit())return;this.editId=item.id;if(this.tab==='customers')this.customer={...(item as Customer)};else this.product={...(item as Product)};this.modal=this.tab==='customers'?'customer':'product';}
  save(){
    this.error='';
    const done=()=>{this.success='اطلاعات با موفقیت ذخیره شد.';this.modal='';this.load();setTimeout(()=>this.success='',2500)};
    const failed=(e:any)=>this.error=e?.error?.detail||'ذخیره‌سازی انجام نشد.';
    if(this.tab==='customers'){
      const request=this.editId?this.api.updateCustomer(this.editId,this.customer):this.api.createCustomer(this.customer);
      request.subscribe({next:done,error:failed});
    } else {
      const request=this.editId?this.api.updateProduct(this.editId,this.product):this.api.createProduct(this.product);
      request.subscribe({next:done,error:failed});
    }
  }
  remove(id:number){
    if(!this.canDelete()||!confirm('این رکورد حذف شود؟'))return;
    const failed=(e:any)=>this.error=e?.error?.detail||'حذف انجام نشد.';
    if(this.tab==='customers') this.api.deleteCustomer(id).subscribe({next:()=>this.load(),error:failed});
    else this.api.deleteProduct(id).subscribe({next:()=>this.load(),error:failed});
  }
}
