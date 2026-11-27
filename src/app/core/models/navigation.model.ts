export interface NavigationItem {
  label: string;
  icon: string;
  route?: string;
  badge?: string;
  children?: NavigationItem[];
}
