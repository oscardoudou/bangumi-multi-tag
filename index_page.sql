-- table for Index and IndexSubject
create table index(
    index_id integer primary key,
    author_name varchar not null,
    fav_cnt integer not null,
    created_at timestamp with time zone NOT NULL,
    description text
);
create table index_subject(
    index_id integer not null,
    subject_id integer not null,
    subject_name text not null,
    comment text
);

alter table index_subject add constraint
fk_index_subject_on_index_id foreign key(index_id) references index(index_id);

alter table index_subject add unique (index_id, subject_id);

-- tackle duplicate index_subject record by leveraging a temp table
create table index_subject_temp(
    index_id integer not null,
    subject_id integer not null,
    subject_name text not null,
    comment text
);

alter table index_subject_temp add constraint
fk_index_subject_temp_on_index_id foreign key(index_id) references index(index_id);


-- 去重
-- https://stackoverflow.com/questions/21482695/ignore-duplicates-when-importing-from-csv
-- visualize the duplicate

select * from (
                  select count(*) as dup_cnt, index_id, subject_id
                  from index_subject_temp
                  group by index_id, subject_id
              ) dup_cnt_t
where dup_cnt > 1
--
select  * from index_subject_temp t1, index_subject_temp t2
where t1.ctid < t2.ctid
and t1.index_id = t2.index_id
and t1.subject_id = t2.subject_id
--
select ctid, * from index_subject_temp where ctid not in (
    select min(ctid) from index_subject_temp group by index_id, subject_id
    )
-- remove duplicate using ctid
delete from index_subject_temp where ctid not in (
    select min(ctid) from index_subject_temp group by index_id, subject_id
    )

-- copy from temp table
insert into index_subject select * from index_subject_temp