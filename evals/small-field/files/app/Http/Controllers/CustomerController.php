<?php

namespace App\Http\Controllers;

use App\Actions\Customers\CreateCustomer;
use App\Actions\Customers\UpdateCustomer;
use App\Http\Requests\CustomerRequest;
use App\Models\Customer;

class CustomerController extends Controller
{
    public function store(CustomerRequest $request, CreateCustomer $create)
    {
        $customer = $create->handle($request->validated('name'), $request->validated('email'));

        return redirect()->route('customers.edit', $customer);
    }

    public function edit(Customer $customer)
    {
        return view('customers.form', ['customer' => $customer]);
    }

    public function update(CustomerRequest $request, Customer $customer, UpdateCustomer $update)
    {
        $update->handle($customer, $request->validated('name'), $request->validated('email'));

        return redirect()->route('customers.edit', $customer);
    }
}
