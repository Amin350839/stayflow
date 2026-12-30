create table bookings (
  external_id text primary key,
  property_name text not null,
  guest_name text not null,
  check_in date not null,
  check_out date not null check (check_out > check_in),
  language text not null,
  status text not null
);
create table cleaning_tasks (
  booking_id text primary key references bookings(external_id),
  scheduled_for date not null,
  status text not null
);
alter table bookings enable row level security;
alter table cleaning_tasks enable row level security;
