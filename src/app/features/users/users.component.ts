import { Component, inject } from '@angular/core';
import { CommonModule, DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { PermissionService } from '../../core/services/permission.service';
import { User } from '../../core/models/auth.model';

@Component({
  standalone: true,
  imports: [CommonModule, FormsModule, DatePipe],
  template: `
<div class="page">
  <div class="heading">
    <div><span class="eyebrow">ADMINISTRATION · SECURITY</span><h1>Users & Access</h1><p>مدیریت کاربران، نقش‌ها و رمز عبور با کنترل دسترسی ادمین.</p></div>
    @if (isAdmin()) { <button class="primary" (click)="openCreate()">＋ کاربر جدید</button> }
  </div>

  @if (!isAdmin()) { <div class="notice">برای ایجاد کاربر یا تغییر رمز عبور سایر کاربران باید با حساب دارای دسترسی Administrator وارد شوید.</div> }

  <div class="stats"><div><b>{{users().length}}</b><span>Total users</span></div><div><b>{{activeCount()}}</b><span>Active</span></div><div><b>{{roleCount()}}</b><span>Roles</span></div><div><b>{{permissionCount()}}</b><span>Permissions</span></div></div>
  <section class="card"><div class="toolbar"><input [(ngModel)]="query" placeholder="Search users..."/><select [(ngModel)]="roleFilter"><option value="">All roles</option><option value="admin">Administrator</option><option value="manager">Manager</option><option value="operator">Operator</option></select></div>
  <table><thead><tr><th>User</th><th>Username</th><th>Role</th><th>Status</th><th>Last login</th><th>Actions</th></tr></thead><tbody>
    @for(user of filtered();track user.id){<tr><td><div class="user"><span>{{initials(user.fullName)}}</span><div><strong>{{user.fullName}}</strong><small>{{user.email}}</small></div></div></td><td>{{user.username}}</td><td><span class="role">{{roleName(user)}}</span></td><td><span class="status" [class.off]="!user.active">{{user.active?'Active':'Inactive'}}</span></td><td>{{user.lastLogin ? (user.lastLogin | date:'medium') : '—'}}</td><td class="actions"><button (click)="toggle(user)">{{user.active?'غیرفعال':'فعال'}}</button>@if(isAdmin()){<button (click)="openPassword(user)">🔑 تغییر رمز</button>}</td></tr>}
  </tbody></table></section>

  @if (modal === 'create') { <div class="backdrop" (click)="closeModal()"><section class="modal" (click)="$event.stopPropagation()"><header><div><span>ADMIN USER MANAGEMENT</span><h2>ایجاد کاربر جدید</h2><p>رمز عبور اولیه برای کاربر جدید الزامی است.</p></div><button class="close" (click)="closeModal()">×</button></header>
    @if(error){<div class="error">{{error}}</div>}<div class="form-grid"><label><span>نام و نام خانوادگی</span><input [(ngModel)]="form.fullName"></label><label><span>نام کاربری</span><input [(ngModel)]="form.username"></label><label><span>ایمیل</span><input [(ngModel)]="form.email" type="email"></label><label><span>نقش</span><select [(ngModel)]="form.roleId"><option value="operator">Operator</option><option value="manager">Manager</option><option value="admin">Administrator</option></select></label><label><span>رمز عبور</span><input [(ngModel)]="form.password" type="password" autocomplete="new-password"></label><label><span>تکرار رمز عبور</span><input [(ngModel)]="form.confirmPassword" type="password" autocomplete="new-password"></label></div><footer><button class="ghost" (click)="closeModal()">انصراف</button><button class="primary" (click)="createUser()">ایجاد کاربر</button></footer></section></div> }

  @if (modal === 'password' && selectedUser) { <div class="backdrop" (click)="closeModal()"><section class="modal small" (click)="$event.stopPropagation()"><header><div><span>PASSWORD ADMINISTRATION</span><h2>تغییر رمز عبور</h2><p>{{selectedUser.fullName}} · {{selectedUser.username}}</p></div><button class="close" (click)="closeModal()">×</button></header>
    @if(error){<div class="error">{{error}}</div>}<div class="form-grid one"><label><span>رمز عبور جدید</span><input [(ngModel)]="passwordForm.password" type="password" autocomplete="new-password"></label><label><span>تکرار رمز عبور</span><input [(ngModel)]="passwordForm.confirm" type="password" autocomplete="new-password"></label></div><footer><button class="ghost" (click)="closeModal()">انصراف</button><button class="primary" (click)="changePassword()">ذخیره رمز عبور</button></footer></section></div> }
</div>`,
  styles: [`
:host{display:block}.page{padding:34px}.heading{display:flex;justify-content:space-between;gap:20px;align-items:end}.eyebrow{font-size:11px;letter-spacing:.14em;color:#777}.heading h1{margin:8px 0;font-size:34px}.heading p{color:#777}.primary{border:0;background:#6557ee;color:white;padding:13px 18px;border-radius:12px;font-weight:800;cursor:pointer}.notice{margin:18px 0;padding:14px 16px;border:1px solid #f1d59b;background:#fff8e8;border-radius:14px;color:#815d18;font-size:13px}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:28px 0}.stats div{background:white;border:1px solid #eceef5;border-radius:18px;padding:20px}.stats b{display:block;font-size:27px}.stats span{color:#7b8193;font-size:13px}.card{background:white;border:1px solid #eceef5;border-radius:20px;overflow:hidden}.toolbar{display:flex;gap:12px;padding:18px;border-bottom:1px solid #eee}.toolbar input,.toolbar select{padding:12px 14px;border:1px solid #e5e7ef;border-radius:10px;background:white}.toolbar input{flex:1}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:16px 18px;border-bottom:1px solid #f0f1f5;font-size:13px}th{font-size:11px;color:#858a9d;text-transform:uppercase}.user{display:flex;align-items:center;gap:12px}.user>span{width:38px;height:38px;border-radius:12px;background:#eeeafd;color:#6557ee;display:grid;place-items:center;font-weight:900}.user small{display:block;color:#8a8fa0;margin-top:4px}.role{padding:6px 10px;border-radius:8px;background:#f2f1ff;color:#5a4ee0;font-size:11px;font-weight:800}.status{color:#17834f;background:#eaf8f1;padding:6px 10px;border-radius:8px;font-size:11px;font-weight:800}.status.off{color:#a85b21;background:#fff4e7}.actions{display:flex;gap:7px;white-space:nowrap}.actions button{border:1px solid #e1e4ec;background:#fff;border-radius:9px;padding:7px 10px;cursor:pointer;font-size:11px;font-weight:700}.backdrop{position:fixed;inset:0;background:rgba(15,18,35,.5);backdrop-filter:blur(7px);display:grid;place-items:center;padding:20px;z-index:1000}.modal{width:min(680px,100%);background:var(--surface-card,#fff);color:var(--text-primary,#172033);border-radius:24px;box-shadow:0 30px 90px rgba(0,0,0,.22);overflow:hidden}.modal.small{width:min(520px,100%)}.modal header{display:flex;justify-content:space-between;gap:20px;padding:24px;border-bottom:1px solid #e5e7eb}.modal header span{font-size:10px;letter-spacing:.12em;color:#6557ee;font-weight:800}.modal h2{margin:7px 0 5px}.modal p{margin:0;color:#667085;font-size:12px}.close{border:0;background:#f5f6fa;width:38px;height:38px;border-radius:12px;font-size:25px;cursor:pointer}.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:24px}.form-grid.one{grid-template-columns:1fr}label{display:grid;gap:7px}label span{font-size:11px;font-weight:800}input,select{font:inherit;border:1px solid #dfe3ea;background:#f8f9fc;color:#172033;border-radius:12px;padding:12px;outline:none}input:focus,select:focus{border-color:#6557ee;box-shadow:0 0 0 3px #efedff}.error{margin:18px 24px 0;padding:10px 12px;border-radius:10px;background:#fff0f0;color:#b42318;font-size:12px;font-weight:700}footer{display:flex;justify-content:flex-end;gap:10px;padding:18px 24px;border-top:1px solid #e5e7eb}.ghost{border:0;background:#f5f6fa;padding:11px 18px;border-radius:11px;font-weight:800;cursor:pointer}footer .primary{padding:11px 18px}@media(max-width:900px){.stats{grid-template-columns:repeat(2,1fr)}.page{padding:20px}table{min-width:900px}.card{overflow:auto}}@media(max-width:600px){.form-grid{grid-template-columns:1fr}.modal header{padding:18px}}
`]})
export class UsersComponent {
  private readonly permissions = inject(PermissionService);
  query=''; roleFilter=''; modal:''|'create'|'password'=''; selectedUser:User|undefined; error='';
  form={fullName:'',username:'',email:'',roleId:'operator',password:'',confirmPassword:''};
  passwordForm={password:'',confirm:''};
  readonly users=this.permissions.users;
  activeCount=()=>this.users().filter(u=>u.active).length;
  roleCount=()=>this.permissions.roles().length;
  permissionCount=()=>this.permissions.permissions.length;
  isAdmin=()=>this.permissions.isAdmin();
  filtered=()=>this.users().filter(u=>(!this.query||`${u.fullName} ${u.email} ${u.username}`.toLowerCase().includes(this.query.toLowerCase()))&&(!this.roleFilter||u.roleIds.includes(this.roleFilter)));
  roleName=(u:User)=>this.permissions.roles().find(r=>r.id===u.roleIds[0])?.name??'—';
  initials=(name:string)=>name.split(' ').map(x=>x[0]).join('').slice(0,2).toUpperCase();

  openCreate(){if(!this.isAdmin())return;this.reset();this.modal='create';}
  openPassword(user:User){if(!this.isAdmin())return;this.selectedUser=user;this.passwordForm={password:'',confirm:''};this.error='';this.modal='password';}
  closeModal(){this.modal='';this.selectedUser=undefined;this.error='';}
  reset(){this.form={fullName:'',username:'',email:'',roleId:'operator',password:'',confirmPassword:''};this.error='';}
  createUser(){
    if(!this.isAdmin())return;
    if(!this.form.fullName.trim()||!this.form.username.trim()||!this.form.password){this.error='نام، نام کاربری و رمز عبور الزامی است.';return;}
    if(this.form.password.length<8){this.error='رمز عبور باید حداقل ۸ کاراکتر باشد.';return;}
    if(this.form.password!==this.form.confirmPassword){this.error='تکرار رمز عبور صحیح نیست.';return;}
    if(this.permissions.findUserByUsername(this.form.username)){this.error='این نام کاربری قبلاً ثبت شده است.';return;}
    const user:User={id:`u-${Date.now()}`,fullName:this.form.fullName.trim(),email:this.form.email.trim()||`${this.form.username}@ashkanerp.local`,username:this.form.username.trim(),roleIds:[this.form.roleId],active:true};
    this.permissions.addUser(user,this.form.password);this.closeModal();
  }
  changePassword(){
    if(!this.isAdmin()||!this.selectedUser)return;
    if(this.passwordForm.password.length<8){this.error='رمز عبور باید حداقل ۸ کاراکتر باشد.';return;}
    if(this.passwordForm.password!==this.passwordForm.confirm){this.error='تکرار رمز عبور صحیح نیست.';return;}
    this.permissions.changePassword(this.selectedUser.id,this.passwordForm.password);this.closeModal();
  }
  toggle(u:User){this.permissions.users.update(list=>list.map(x=>x.id===u.id?{...x,active:!x.active}:x));localStorage.setItem('ashkanerp.users',JSON.stringify(this.permissions.users()));}
}
